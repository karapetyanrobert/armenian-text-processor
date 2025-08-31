# 🪟 Windows-ի համար տեղադրման հրահանգներ

## 📋 Նախապայմաններ

- Windows 10/11
- Python 3.7+ (առաջարկվում է Python 3.9+)
- pip (Python package installer)
- Միկրոֆոն (ձայնագրության համար)

## 🚀 Քայլ առ քայլ տեղադրում

### 1. Python-ի տեղադրում

1. **Ներբեռնեք Python-ը** [python.org](https://www.python.org/downloads/) կայքից
2. **Տեղադրման ընթացքում** ✅ նշեք "Add Python to PATH" տարբերակը
3. **Ստուգեք տեղադրումը** Command Prompt-ում:

```cmd
python --version
pip --version
```

### 2. Կախվածությունների տեղադրում

#### Առաջին փորձ (ստանդարտ):
```cmd
pip install -r requirements.txt
```

#### Եթե pyaudio-ի հետ խնդիրներ կան (Windows-ում հաճախակի):

```cmd
# Տեղադրեք pipwin
pip install pipwin

# Տեղադրեք pyaudio pipwin-ի միջոցով
pipwin install pyaudio

# Մնացած կախվածությունները
pip install SpeechRecognition openai python-dotenv pydub nltk spacy transformers torch numpy pandas
```

#### Եթե դեռ խնդիրներ կան:

```cmd
# Փորձեք conda-ի միջոցով
conda install pyaudio

# Կամ ներբեռնեք wheel ֆայլը
# https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
# Օրինակ: PyAudio‑0.2.11‑cp39‑cp39‑win_amd64.whl
pip install PyAudio‑0.2.11‑cp39‑cp39‑win_amd64.whl
```

### 3. Միկրոֆոնի կարգավորում

1. **Ստուգեք միկրոֆոնը**:
   - Աջ սեղմեք Start կոճակի վրա
   - Ընտրեք "Settings" → "System" → "Sound"
   - Ստուգեք "Input" բաժինը

2. **Միկրոֆոնի թույլտվություններ**:
   - Settings → Privacy & Security → Microphone
   - Միացրեք "Microphone access"
   - Միացրեք "Let apps access your microphone"

### 4. Փորձարկում

#### Պարզ տարբերակ (առանց ձայնագրության):
```cmd
python test_example.py
```

#### Ամբողջական տարբերակ (ձայնագրությամբ):
```cmd
python armenian_task_extractor.py
```

## 🐛 Խնդիրների լուծում

### PyAudio-ի սխալներ

**Սխալ**: `Microsoft Visual C++ 14.0 is required`

**Լուծում**:
1. Ներբեռնեք [Microsoft Visual C++ Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe)
2. Տեղադրեք
3. Կրկին փորձեք `pip install pyaudio`

**Սխալ**: `pip install pyaudio` չի աշխատում

**Լուծում**:
```cmd
# Օգտագործեք conda
conda install pyaudio

# Կամ ներբեռնեք pre-compiled wheel
pip install pipwin
pipwin install pyaudio
```

### Միկրոֆոնի խնդիրներ

**Սխալ**: "Default input device not found"

**Լուծում**:
1. Ստուգեք միկրոֆոնի միացումը
2. Ստուգեք Windows-ի ձայնի կարգավորումները
3. Փորձեք այլ միկրոֆոն

**Սխալ**: "Microphone access denied"

**Լուծում**:
1. Settings → Privacy → Microphone
2. Միացրեք "Allow apps to access your microphone"
3. Միացրեք "Allow desktop apps to access your microphone"

### Speech Recognition-ի խնդիրներ

**Սխալ**: "Internet connection required"

**Լուծում**:
- Google Speech Recognition-ը պահանջում է ինտերնետ կապ
- Ստուգեք ֆայրվոլի կարգավորումները
- Փորձեք այլ ցանց

## 🔧 Այլընտրանքային լուծումներ

### 1. Conda-ի օգտագործում

```cmd
# Տեղադրեք Miniconda
# https://docs.conda.io/en/latest/miniconda.html

# Ստեղծեք նոր environment
conda create -n armenian_tasks python=3.9
conda activate armenian_tasks

# Տեղադրեք կախվածությունները
conda install pyaudio
pip install SpeechRecognition openai python-dotenv
```

### 2. Virtual Environment

```cmd
# Ստեղծեք virtual environment
python -m venv armenian_env

# Ակտիվացրեք
armenian_env\Scripts\activate

# Տեղադրեք կախվածությունները
pip install -r requirements.txt
```

### 3. Docker (առաջարկվում է փորձառու օգտագործողների համար)

```dockerfile
FROM python:3.9-slim

RUN apt-get update && apt-get install -y \
    portaudio19-dev \
    python3-pyaudio \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["python", "armenian_task_extractor.py"]
```

## 📱 Ձայնագրության փորձարկում

### Հիմնական փորձարկում

1. **Միկրոֆոնի ստուգում**:
```cmd
python -c "import pyaudio; p = pyaudio.PyAudio(); print('Միկրոֆոններ:', p.get_device_count())"
```

2. **Պարզ ձայնագրություն**:
```cmd
python -c "
import pyaudio
import wave

CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100

p = pyaudio.PyAudio()
stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK)

print('Ձայնագրությունը սկսվում է...')
frames = []
for i in range(0, int(RATE / CHUNK * 3)):  # 3 վայրկյան
    data = stream.read(CHUNK)
    frames.append(data)

print('Ձայնագրությունը ավարտվեց')
stream.stop_stream()
stream.close()
p.terminate()
"
```

## 🎯 Հաջողության ցուցանիշներ

✅ **Հաջող տեղադրում**:
- Python-ը աշխատում է
- PyAudio-ն տեղադրված է
- Միկրոֆոնը ճանաչվում է
- Speech Recognition-ը աշխատում է

❌ **Խնդիրներ**:
- PyAudio-ի տեղադրման սխալներ
- Միկրոֆոնի մուտքի խնդիրներ
- Ինտերնետ կապի խնդիրներ

## 📞 Աջակցություն

Եթե խնդիրներ ունեք:

1. **Ստուգեք Python տարբերակը**: `python --version`
2. **Ստուգեք pip-ը**: `pip --version`
3. **Ստուգեք միկրոֆոնը**: Windows Sound Settings
4. **Ստուգեք ինտերնետ կապը**
5. **Փորձեք պարզ տարբերակը**: `python test_example.py`

---

**Հաջողություն ձայնագրության հետ! 🎤✨**

