from flask import Flask, render_template, request, jsonify, session
import json
import os
from datetime import datetime, timedelta
from simple_armenian_extractor import SimpleArmenianTaskExtractor
import logging
import speech_recognition as sr
import tempfile
import wave
from pydub import AudioSegment # Added for audio format conversion

# Set ffmpeg and ffprobe paths for Windows
import os
if os.name == 'nt':  # Windows
    ffmpeg_base = os.path.join(os.environ.get('LOCALAPPDATA', ''), 
                               'Microsoft', 'WinGet', 'Packages',
                               'Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe',
                               'ffmpeg-8.0-full_build', 'bin')
    
    ffmpeg_path = os.path.join(ffmpeg_base, 'ffmpeg.exe')
    ffprobe_path = os.path.join(ffmpeg_base, 'ffprobe.exe')
    
    if os.path.exists(ffmpeg_path) and os.path.exists(ffprobe_path):
        # Set environment variables for pydub
        os.environ['FFMPEG_BINARY'] = ffmpeg_path
        os.environ['FFPROBE_BINARY'] = ffprobe_path
        
        # Also set AudioSegment properties as backup
        AudioSegment.converter = ffmpeg_path
        
        print(f"FFmpeg path set to: {ffmpeg_path}")
        print(f"FFprobe path set to: {ffprobe_path}")
        print("Environment variables set for pydub")
    else:
        print(f"FFmpeg or FFprobe not found at expected paths:")
        print(f"  FFmpeg: {ffmpeg_path}")
        print(f"  FFprobe: {ffprobe_path}")
        print("Please ensure both ffmpeg.exe and ffprobe.exe are installed")

app = Flask(__name__)
app.secret_key = 'armenian_tasks_secret_key_2024'

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WebArmenianTaskExtractor:
    def __init__(self):
        self.extractor = SimpleArmenianTaskExtractor()
        self.tasks_file = 'web_tasks.json'
        self.load_tasks()
    
    def load_tasks(self):
        """Load existing tasks from JSON file"""
        try:
            if os.path.exists(self.tasks_file):
                with open(self.tasks_file, 'r', encoding='utf-8') as f:
                    self.tasks = json.load(f)
            else:
                self.tasks = []
        except Exception as e:
            logger.error(f"Error loading tasks: {e}")
            self.tasks = []
    
    def save_tasks(self):
        """Save tasks to JSON file"""
        try:
            with open(self.tasks_file, 'w', encoding='utf-8') as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            logger.error(f"Error saving tasks: {e}")
            return False
    
    def add_tasks(self, new_tasks):
        """Add new tasks to existing ones"""
        for task in new_tasks:
            # Map fields from simple_armenian_extractor to web format
            web_task = {
                'id': len(self.tasks) + 1,
                'description': task.get('description', ''),
                'task_type': task.get('type', 'այլ'),
                'priority': self._map_priority(task.get('priority', 5)),
                'time_category': self._map_time_info(task.get('time_info', {})),
                'original_sentence': task.get('original_sentence', ''),
                'created_at': datetime.now().isoformat()
            }
            self.tasks.append(web_task)
        return self.save_tasks()
    
    def _map_priority(self, priority):
        """Map numeric priority to text priority"""
        if isinstance(priority, int):
            if priority <= 2:
                return 'High'
            elif priority <= 4:
                return 'Medium'
            else:
                return 'Low'
        return 'Medium'
    
    def _map_time_info(self, time_info):
        """Map time_info object to time_category string"""
        if not time_info:
            return 'No specific time'
        
        if 'date' in time_info:
            date_obj = datetime.fromisoformat(time_info['date']).date()
            today = datetime.now().date()
            
            if date_obj == today:
                return 'այսօր'
            elif date_obj == today + timedelta(days=1):
                return 'վաղը'
            elif 'relative_days' in time_info:
                if time_info['relative_days'] <= 7:
                    return f'{time_info["relative_days"]} օր հետո'
                elif time_info['relative_days'] <= 14:
                    return 'այս շաբաթ'
                else:
                    return 'այս ամիս'
        
        if 'season' in time_info:
            return f'{time_info["season"]} {time_info["year"]}'
        
        return 'No specific time'
    
    def get_tasks_by_priority(self):
        """Get tasks grouped by priority"""
        priority_groups = {}
        for task in self.tasks:
            priority = task.get('priority', 'Medium')
            if priority not in priority_groups:
                priority_groups[priority] = []
            priority_groups[priority].append(task)
        return priority_groups
    
    def get_tasks_by_time(self):
        """Get tasks grouped by time category"""
        time_groups = {}
        for task in self.tasks:
            time_category = task.get('time_category', 'No specific time')
            if time_category not in time_groups:
                time_groups[time_category] = []
            time_groups[time_category].append(task)
        return time_groups

# Initialize the extractor
task_extractor = WebArmenianTaskExtractor()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/extract_tasks', methods=['POST'])
def extract_tasks():
    """Extract tasks from text input"""
    try:
        data = request.get_json()
        text = data.get('text', '').strip()
        
        if not text:
            return jsonify({'error': 'Խնդրում ենք մուտքագրել տեքստ'}), 400
        
        # Extract tasks using the existing logic
        tasks = task_extractor.extractor.extract_tasks(text)
        
        if not tasks:
            return jsonify({'error': 'Առաջադրանքներ չեն գտնվել տեքստում'}), 400
        
        # Add tasks to storage
        success = task_extractor.add_tasks(tasks)
        
        if success:
            return jsonify({
                'success': True,
                'tasks': tasks,
                'message': f'Հաջողությամբ առանձնացվել է {len(tasks)} առաջադրանք'
            })
        else:
            return jsonify({'error': 'Սխալ առաջադրանքները պահպանելիս'}), 500
            
    except Exception as e:
        logger.error(f"Error extracting tasks: {e}")
        return jsonify({'error': f'Սխալ: {str(e)}'}), 500

@app.route('/record_audio', methods=['POST'])
def record_audio():
    """Record audio and convert to text"""
    temp_files = []  # Track all temporary files for cleanup
    
    try:
        # Check if audio file is present
        if 'audio' not in request.files:
            return jsonify({'error': 'Ձայնագրություն չի գտնվել'}), 400
        
        audio_file = request.files['audio']
        
        if audio_file.filename == '':
            return jsonify({'error': 'Ձայնագրություն չի ընտրվել'}), 400
        
        # Save audio file temporarily
        temp_dir = tempfile.gettempdir()
        filename = audio_file.filename.lower()
        
        try:
            # Convert different audio formats to WAV (which speech_recognition can process)
            if filename.endswith('.m4a'):
                # Process M4A file
                temp_m4a_path = os.path.join(temp_dir, f'temp_audio_{os.getpid()}.m4a')
                logger.info(f"Saving M4A file to: {temp_m4a_path}")
                logger.info(f"Temp directory exists: {os.path.exists(temp_dir)}")
                logger.info(f"Temp directory path: {temp_dir}")
                logger.info(f"Audio file name: {audio_file.filename}")
                logger.info(f"Audio file content type: {audio_file.content_type}")
                
                audio_file.save(temp_m4a_path)
                logger.info(f"File saved, checking if exists: {os.path.exists(temp_m4a_path)}")
                
                if os.path.exists(temp_m4a_path):
                    temp_files.append(temp_m4a_path)
                    logger.info(f"M4A file saved successfully, size: {os.path.getsize(temp_m4a_path)} bytes")
                else:
                    logger.error(f"Failed to save M4A file to: {temp_m4a_path}")
                    return jsonify({'error': 'Սխալ ֆայլը պահպանելիս'}), 500
                
                # Convert M4A to WAV
                logger.info("Converting M4A to WAV...")
                logger.info(f"Reading M4A file: {temp_m4a_path}")
                audio = AudioSegment.from_file(temp_m4a_path, format="m4a")
                logger.info(f"Audio loaded, duration: {len(audio)}ms")
                
                temp_wav_path = os.path.join(temp_dir, f'temp_audio_{os.getpid()}.wav')
                logger.info(f"Exporting to WAV: {temp_wav_path}")
                audio.export(temp_wav_path, format="wav")
                
                logger.info(f"WAV export completed, checking if exists: {os.path.exists(temp_wav_path)}")
                if os.path.exists(temp_wav_path):
                    temp_files.append(temp_wav_path)
                    logger.info(f"WAV file created successfully, size: {os.path.getsize(temp_wav_path)} bytes")
                else:
                    logger.error(f"Failed to create WAV file: {temp_wav_path}")
                    return jsonify({'error': 'Սխալ WAV ֆայլ ստեղծելիս'}), 500
                
            elif filename.endswith('.mp3'):
                # Process MP3 file
                temp_mp3_path = os.path.join(temp_dir, f'temp_audio_{os.getpid()}.mp3')
                logger.info(f"Saving MP3 file to: {temp_mp3_path}")
                audio_file.save(temp_mp3_path)
                
                if os.path.exists(temp_mp3_path):
                    temp_files.append(temp_mp3_path)
                    logger.info(f"MP3 file saved successfully, size: {os.path.getsize(temp_mp3_path)} bytes")
                else:
                    logger.error(f"Failed to save MP3 file to: {temp_mp3_path}")
                    return jsonify({'error': 'Սխալ MP3 ֆայլը պահպանելիս'}), 500
                
                # Convert MP3 to WAV
                logger.info("Converting MP3 to WAV...")
                audio = AudioSegment.from_file(temp_mp3_path, format="mp3")
                temp_wav_path = os.path.join(temp_dir, f'temp_audio_{os.getpid()}.wav')
                audio.export(temp_wav_path, format="wav")
                
                if os.path.exists(temp_wav_path):
                    temp_files.append(temp_wav_path)
                    logger.info(f"WAV file created successfully, size: {os.path.getsize(temp_wav_path)} bytes")
                else:
                    logger.error(f"Failed to create WAV file: {temp_wav_path}")
                    return jsonify({'error': 'Սխալ WAV ֆայլ ստեղծելիս'}), 500
                
            elif filename.endswith('.wav'):
                # Direct WAV file processing
                temp_wav_path = os.path.join(temp_dir, f'temp_audio_{os.getpid()}.wav')
                logger.info(f"Saving WAV file to: {temp_wav_path}")
                audio_file.save(temp_wav_path)
                
                if os.path.exists(temp_wav_path):
                    temp_files.append(temp_wav_path)
                    logger.info(f"WAV file saved successfully, size: {os.path.getsize(temp_wav_path)} bytes")
                else:
                    logger.error(f"Failed to save WAV file to: {temp_wav_path}")
                    return jsonify({'error': 'Սխալ WAV ֆայլը պահպանելիս'}), 500
                
            else:
                # Try other formats
                temp_audio_path = os.path.join(temp_dir, f'temp_audio_{os.getpid()}')
                logger.info(f"Saving audio file to: {temp_audio_path}")
                audio_file.save(temp_audio_path)
                
                if os.path.exists(temp_audio_path):
                    temp_files.append(temp_audio_path)
                    logger.info(f"Audio file saved successfully, size: {os.path.getsize(temp_audio_path)} bytes")
                else:
                    logger.error(f"Failed to save audio file to: {temp_audio_path}")
                    return jsonify({'error': 'Սխալ ձայնային ֆայլը պահպանելիս'}), 500
                
                # Try to convert any format to WAV
                logger.info("Converting audio to WAV...")
                audio = AudioSegment.from_file(temp_audio_path)
                temp_wav_path = os.path.join(temp_dir, f'temp_audio_{os.getpid()}.wav')
                audio.export(temp_wav_path, format="wav")
                
                if os.path.exists(temp_wav_path):
                    temp_files.append(temp_wav_path)
                    logger.info(f"WAV file created successfully, size: {os.path.getsize(temp_wav_path)} bytes")
                else:
                    logger.error(f"Failed to create WAV file: {temp_wav_path}")
                    return jsonify({'error': 'Սխալ WAV ֆայլ ստեղծելիս'}), 500
            
            # Now process the WAV file
            logger.info(f"Processing WAV file: {temp_wav_path}")
            logger.info(f"WAV file exists: {os.path.exists(temp_wav_path)}")
            logger.info(f"WAV file size: {os.path.getsize(temp_wav_path)} bytes")
            
            recognizer = sr.Recognizer()
            
            try:
                with sr.AudioFile(temp_wav_path) as source:
                    logger.info("Recording audio data...")
                    audio_data = recognizer.record(source)
                    logger.info("Audio data recorded, sending to Google Speech Recognition...")
                    text = recognizer.recognize_google(audio_data, language='hy-AM')
                    logger.info(f"Speech recognition successful, text: {text[:100]}...")
                    
                    return jsonify({
                        'success': True,
                        'text': text,
                        'message': 'Ձայնագրությունը հաջողությամբ վերածվեց տեքստի'
                    })
            except Exception as e:
                logger.error(f"Error in speech recognition: {e}")
                return jsonify({'error': f'Սխալ ձայնաճանաչման մեջ: {str(e)}'}), 500
                
        except sr.UnknownValueError:
            return jsonify({'error': 'Ձայնագրությունը չի կարող վերանայվել'}), 400
            
        except sr.RequestError as e:
            return jsonify({'error': f'Ձայնաճանաչման սխալ: {str(e)}'}), 500
            
        except Exception as e:
            logger.error(f"Error processing audio: {e}")
            return jsonify({'error': f'Սխալ ձայնագրությունը մշակելիս: {str(e)}'}), 500
            
    except Exception as e:
        logger.error(f"Error processing audio: {e}")
        return jsonify({'error': f'Սխալ ձայնագրությունը մշակելիս: {str(e)}'}), 500
        
    finally:
        # Clean up all temporary files
        cleanup_temp_files(temp_files)

def cleanup_temp_files(temp_files):
    """Safely clean up temporary files"""
    import time
    
    for temp_file in temp_files:
        if temp_file and os.path.exists(temp_file):
            try:
                # Try to remove the file
                os.remove(temp_file)
                logger.info(f"Successfully removed temporary file: {temp_file}")
            except PermissionError:
                # If file is locked, wait a bit and try again
                time.sleep(0.1)
                try:
                    os.remove(temp_file)
                    logger.info(f"Successfully removed temporary file after retry: {temp_file}")
                except Exception as e:
                    logger.warning(f"Could not remove file after retry: {temp_file}, error: {e}")
            except OSError as e:
                logger.warning(f"OS error removing file: {temp_file}, error: {e}")
        else:
            if temp_file:
                logger.warning(f"Temporary file not found: {temp_file}")
            else:
                logger.warning("Empty temp_file path in cleanup")

@app.route('/get_tasks')
def get_tasks():
    """Get all stored tasks"""
    try:
        return jsonify({
            'success': True,
            'tasks': task_extractor.tasks,
            'total': len(task_extractor.tasks)
        })
    except Exception as e:
        logger.error(f"Error getting tasks: {e}")
        return jsonify({'error': f'Սխալ: {str(e)}'}), 500

@app.route('/get_tasks_by_priority')
def get_tasks_by_priority():
    """Get tasks grouped by priority"""
    try:
        priority_groups = task_extractor.get_tasks_by_priority()
        return jsonify({
            'success': True,
            'priority_groups': priority_groups
        })
    except Exception as e:
        logger.error(f"Error getting tasks by priority: {e}")
        return jsonify({'error': f'Սխալ: {str(e)}'}), 500

@app.route('/get_tasks_by_time')
def get_tasks_by_time():
    """Get tasks grouped by time category"""
    try:
        time_groups = task_extractor.get_tasks_by_time()
        return jsonify({
            'success': True,
            'time_groups': time_groups
        })
    except Exception as e:
        logger.error(f"Error getting tasks by time: {e}")
        return jsonify({'error': f'Սխալ: {str(e)}'}), 500

@app.route('/clear_tasks', methods=['POST'])
def clear_tasks():
    """Clear all stored tasks"""
    try:
        task_extractor.tasks = []
        success = task_extractor.save_tasks()
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Բոլոր առաջադրանքները հաջողությամբ ջնջվել են'
            })
        else:
            return jsonify({'error': 'Սխալ առաջադրանքները ջնջելիս'}), 500
            
    except Exception as e:
        logger.error(f"Error clearing tasks: {e}")
        return jsonify({'error': f'Սխալ: {str(e)}'}), 500

@app.route('/delete_task/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Delete a specific task"""
    try:
        task_extractor.tasks = [task for task in task_extractor.tasks if task.get('id') != task_id]
        success = task_extractor.save_tasks()
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Առաջադրանք #{task_id} հաջողությամբ ջնջվել է'
            })
        else:
            return jsonify({'error': 'Սխալ առաջադրանքը ջնջելիս'}), 500
            
    except Exception as e:
        logger.error(f"Error deleting task: {e}")
        return jsonify({'error': f'Սխալ: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
