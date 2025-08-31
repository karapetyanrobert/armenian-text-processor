#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Հայերեն ձայնագրության վերածում տեքստի և առաջադրանքների առանձնացում
Armenian Speech-to-Text and Task Extraction Automation
"""

import speech_recognition as sr
import json
import re
from datetime import datetime, timedelta
from typing import List, Dict, Any
import logging
from pathlib import Path
import os

# Լոգինգի կարգավորում
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('armenian_tasks.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class ArmenianTaskExtractor:
    """Հայերեն տեքստից առաջադրանքների առանձնացնող դաս"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.task_keywords = {
            'սովորել': ['սովորել', 'կարդալ', 'ուսումնասիրել', 'հասկանալ'],
            'գնալ': ['գնալ', 'այցելել', 'հետևել', 'մասնակցել'],
            'անել': ['անել', 'կատարել', 'իրականացնել', 'ավարտել'],
            'գնալ_քնության': ['քնության գնալ', 'քնել', 'հանգստանալ'],
            'հանգստանալ': ['հանգստանալ', 'արձակուրդ գնալ', 'հանգստի գնալ']
        }
        
        self.time_keywords = {
            'այսօր': 0,
            'վաղը': 1,
            'մեկ շաբաթ': 7,
            'երկու շաբաթ': 14,
            'մեկ ամիս': 30,
            'երկու ամիս': 60,
            'ամռանը': 'summer',
            'ձմռանը': 'winter',
            'գարնանը': 'spring',
            'աշնանը': 'autumn'
        }
        
        self.priority_keywords = {
            'առաջինը': 1,
            'երկրորդը': 2,
            'երրորդը': 3,
            'կարևոր': 1,
            'շտապ': 1,
            'անհետաձգելի': 1
        }

    def record_audio(self, duration: int = 10) -> str:
        """Ձայնագրություն և վերածում տեքստի"""
        try:
            with sr.Microphone() as source:
                logging.info("Ձայնագրությունը սկսվում է... խոսեք հիմա:")
                print("🎤 Ձայնագրությունը սկսվում է... խոսեք հիմա:")
                
                # Աշխարհի աղմուկի հարմարեցում
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                
                # Ձայնագրություն
                audio = self.recognizer.listen(source, timeout=duration, phrase_time_limit=duration)
                
                logging.info("Ձայնագրությունը ավարտվեց, վերլուծվում է...")
                print("✅ Ձայնագրությունը ավարտվեց, վերլուծվում է...")
                
                # Google Speech Recognition-ի օգտագործում
                text = self.recognizer.recognize_google(audio, language='hy-AM')
                
                logging.info(f"Ճանաչված տեքստ: {text}")
                print(f"📝 Ճանաչված տեքստ: {text}")
                
                return text
                
        except sr.WaitTimeoutError:
            logging.error("Ձայնագրության ժամանակը լրացավ")
            print("⏰ Ձայնագրության ժամանակը լրացավ")
            return ""
        except sr.UnknownValueError:
            logging.error("Ձայնագրությունը չհաջողվեց ճանաչել")
            print("❌ Ձայնագրությունը չհաջողվեց ճանաչել")
            return ""
        except sr.RequestError as e:
            logging.error(f"Google Speech Recognition սխալ: {e}")
            print(f"❌ Google Speech Recognition սխալ: {e}")
            return ""
        except Exception as e:
            logging.error(f"Անսպասելի սխալ: {e}")
            print(f"❌ Անսպասելի սխալ: {e}")
            return ""

    def extract_tasks(self, text: str) -> List[Dict[str, Any]]:
        """Տեքստից առաջադրանքների առանձնացում"""
        tasks = []
        
        # Տեքստը նախադասությունների բաժանում
        sentences = re.split(r'[.!?]+', text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            task = self._analyze_sentence(sentence)
            if task:
                tasks.append(task)
        
        # Առաջնահերթության համաձայն դասավորում
        tasks.sort(key=lambda x: x['priority'])
        
        return tasks

    def _analyze_sentence(self, sentence: str) -> Dict[str, Any]:
        """Նախադասության վերլուծություն և առաջադրանքի ստեղծում"""
        sentence_lower = sentence.lower()
        
        # Առաջնահերթության որոշում
        priority = 5  # Լռելյայն ցածր առաջնահերթություն
        
        for keyword, value in self.priority_keywords.items():
            if keyword in sentence_lower:
                priority = value
                break
        
        # Ժամանակի որոշում
        time_info = self._extract_time_info(sentence)
        
        # Առաջադրանքի տեսակի որոշում
        task_type = self._determine_task_type(sentence_lower)
        
        # Առաջադրանքի նկարագրություն
        description = self._extract_task_description(sentence)
        
        if description:
            return {
                'description': description,
                'type': task_type,
                'priority': priority,
                'time_info': time_info,
                'original_sentence': sentence,
                'created_at': datetime.now().isoformat()
            }
        
        return None

    def _extract_time_info(self, sentence: str) -> Dict[str, Any]:
        """Ժամանակի տեղեկատվության հանում"""
        sentence_lower = sentence.lower()
        time_info = {}
        
        for keyword, value in self.time_keywords.items():
            if keyword in sentence_lower:
                if isinstance(value, int):
                    if value == 0:  # այսօր
                        time_info['relative_days'] = 0
                        time_info['date'] = datetime.now().date().isoformat()
                    elif value == 1:  # վաղը
                        time_info['relative_days'] = 1
                        time_info['date'] = (datetime.now() + timedelta(days=1)).date().isoformat()
                    else:  # շաբաթներ/ամիսներ
                        time_info['relative_days'] = value
                        time_info['date'] = (datetime.now() + timedelta(days=value)).date().isoformat()
                else:  # սեզոններ
                    time_info['season'] = value
                    time_info['year'] = datetime.now().year
        
        return time_info

    def _determine_task_type(self, sentence: str) -> str:
        """Առաջադրանքի տեսակի որոշում"""
        for task_type, keywords in self.task_keywords.items():
            for keyword in keywords:
                if keyword in sentence:
                    return task_type
        
        return 'այլ'

    def _extract_task_description(self, sentence: str) -> str:
        """Առաջադրանքի նկարագրության հանում"""
        # Հիմնական բանալի բառերի որոնում
        task_patterns = [
            r'պետք է (.+?)(?:\.|$|իսկ)',
            r'ուզում եմ (.+?)(?:\.|$|իսկ)',
            r'պլանավորում եմ (.+?)(?:\.|$|իսկ)',
            r'(.+?)(?:սովորել|կարդալ|անել|կատարել|գնալ)'
        ]
        
        for pattern in task_patterns:
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                description = match.group(1).strip()
                if description and len(description) > 2:
                    return description
        
        # Եթե նախշերը չեն գտնվել, վերադարձնել ամբողջ նախադասությունը
        return sentence.strip()

    def create_task_list(self, tasks: List[Dict[str, Any]]) -> str:
        """Առաջադրանքների ցուցակի ստեղծում"""
        if not tasks:
            return "❌ Առաջադրանքներ չեն գտնվել"
        
        result = "📋 Առաջադրանքների ցուցակ (ըստ առաջնահերթության):\n\n"
        
        for i, task in enumerate(tasks, 1):
            priority_emoji = "🔴" if task['priority'] <= 2 else "🟡" if task['priority'] <= 4 else "🟢"
            time_info = self._format_time_info(task['time_info'])
            
            result += f"{i}. {priority_emoji} {task['description']}\n"
            result += f"   📅 {time_info}\n"
            result += f"   🏷️  {task['type']}\n\n"
        
        return result

    def _format_time_info(self, time_info: Dict[str, Any]) -> str:
        """Ժամանակի տեղեկատվության ֆորմատավորում"""
        if not time_info:
            return "Ժամանակը նշված չէ"
        
        if 'date' in time_info:
            return f"Ամսաթիվ: {time_info['date']}"
        elif 'season' in time_info:
            return f"Սեզոն: {time_info['season']} {time_info['year']}"
        elif 'relative_days' in time_info:
            if time_info['relative_days'] == 0:
                return "Այսօր"
            elif time_info['relative_days'] == 1:
                return "Վաղը"
            else:
                return f"{time_info['relative_days']} օր հետո"
        
        return "Ժամանակը նշված չէ"

    def save_tasks_to_file(self, tasks: List[Dict[str, Any]], filename: str = None):
        """Առաջադրանքների պահպանում ֆայլում"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"armenian_tasks_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(tasks, f, ensure_ascii=False, indent=2)
            
            logging.info(f"Առաջադրանքները պահպանվեցին {filename} ֆայլում")
            print(f"💾 Առաջադրանքները պահպանվեցին {filename} ֆայլում")
            
        except Exception as e:
            logging.error(f"Ֆայլի պահպանման սխալ: {e}")
            print(f"❌ Ֆայլի պահպանման սխալ: {e}")

def main():
    """Հիմնական գործառույթ"""
    print("🎯 Հայերեն ձայնագրության վերածում տեքստի և առաջադրանքների առանձնացում")
    print("=" * 70)
    
    extractor = ArmenianTaskExtractor()
    
    while True:
        print("\n📋 Ընտրեք գործողությունը:")
        print("1. 🎤 Ձայնագրություն և առաջադրանքների առանձնացում")
        print("2. 📝 Տեքստի մուտքագրում և առաջադրանքների առանձնացում")
        print("3. 📁 Նախկին առաջադրանքների բեռնում")
        print("4. ❌ Ելք")
        
        choice = input("\nՁեր ընտրությունը (1-4): ").strip()
        
        if choice == "1":
            print("\n🎤 Ձայնագրությունը սկսվում է...")
            duration = int(input("Ձայնագրության տևողությունը վայրկյաններով (լռելյայն 10): ") or "10")
            
            text = extractor.record_audio(duration)
            if text:
                process_text(extractor, text)
            else:
                print("❌ Ձայնագրությունը չհաջողվեց")
        
        elif choice == "2":
            print("\n📝 Մուտքագրեք հայերեն տեքստը:")
            text = input().strip()
            if text:
                process_text(extractor, text)
            else:
                print("❌ Տեքստը դատարկ է")
        
        elif choice == "3":
            filename = input("Ֆայլի անվանումը: ").strip()
            if filename and os.path.exists(filename):
                try:
                    with open(filename, 'r', encoding='utf-8') as f:
                        tasks = json.load(f)
                    print(extractor.create_task_list(tasks))
                except Exception as e:
                    print(f"❌ Ֆայլի բեռնման սխալ: {e}")
            else:
                print("❌ Ֆայլը չի գտնվել")
        
        elif choice == "4":
            print("👋 Ցտեսություն!")
            break
        
        else:
            print("❌ Անվավեր ընտրություն, փորձեք կրկին")

def process_text(extractor: ArmenianTaskExtractor, text: str):
    """Տեքստի մշակում և առաջադրանքների առանձնացում"""
    print(f"\n📝 Մշակվող տեքստ: {text}")
    
    # Առաջադրանքների առանձնացում
    tasks = extractor.extract_tasks(text)
    
    if tasks:
        # Արդյունքների ցուցադրում
        print("\n" + extractor.create_task_list(tasks))
        
        # Պահպանման հարց
        save_choice = input("\n💾 Ցանկանու՞մ եք պահպանել առաջադրանքները (y/n): ").strip().lower()
        if save_choice in ['y', 'yes', 'այո', 'ա']:
            filename = input("Ֆայլի անվանումը (լռելյայն ավտոմատ): ").strip()
            extractor.save_tasks_to_file(tasks, filename if filename else None)
    else:
        print("❌ Առաջադրանքներ չեն գտնվել տեքստում")

if __name__ == "__main__":
    main()
