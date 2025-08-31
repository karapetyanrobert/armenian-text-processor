#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Հայերեն առաջադրանքների առանձնացման փորձարկման սկրիպտ
Test script for Armenian task extraction
"""

import json
from datetime import datetime, timedelta
from typing import List, Dict, Any
import re

class SimpleArmenianTaskExtractor:
    """Հայերեն տեքստից առաջադրանքների առանձնացնող պարզեցված դաս"""
    
    def __init__(self):
        self.task_keywords = {
            'սովորել': ['սովորել', 'կարդալ', 'ուսումնասիրել', 'հասկանալ'],
            'գնալ': ['գնալ', 'այցելել', 'հետևել', 'մասնակցել'],
            'անել': ['անել', 'կատարել', 'իրականացնել', 'ավարտել'],
            'քնել': ['քնել', 'քնության գնալ', 'հանգստանալ'],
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

def test_armenian_task_extraction():
    """Հայերեն առաջադրանքների առանձնացման փորձարկում"""
    print("🧪 Հայերեն առաջադրանքների առանձնացման փորձարկում")
    print("=" * 60)
    
    # Օրինակ տեքստեր
    test_cases = [
        {
            "name": "Հիմնական օրինակ",
            "text": "Ես այսօր ունեմ 3 կարևոր առաջադրանք առաջինը պետք է անեմ մաթեմաթիկան իսկ դրանից հետո ֆիզիկան իսկ վերջում անգլերեն իսկ վաղը պետք է գնամ տատիկիս տուն մեկ շաբաթ անց պետք է քնության լինեմ իսկ ընդհանրապես պլանավորում եմ հաջորդ տարի ամռանը հանգստանալ"
        },
        {
            "name": "Պարզ առաջադրանքներ",
            "text": "Այսօր պետք է կարդալ գիրք վաղը գնալ խանութ մեկ ամիս հետո պետք է անցնել քննություն"
        },
        {
            "name": "Առաջնահերթություններ",
            "text": "Առաջինը պետք է անեմ շտապ աշխատանք երկրորդը կարդալ փաստաթղթեր երրորդը գնալ հանդիպման"
        }
    ]
    
    extractor = SimpleArmenianTaskExtractor()
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 Փորձարկում {i}: {test_case['name']}")
        print("-" * 40)
        print(f"Տեքստ: {test_case['text']}")
        
        # Առաջադրանքների առանձնացում
        tasks = extractor.extract_tasks(test_case['text'])
        
        if tasks:
            print(f"\n✅ Գտնվել է {len(tasks)} առաջադրանք:")
            print(extractor.create_task_list(tasks))
            
            # JSON տեսքով ցուցադրում
            print("\n📄 JSON տեսքով:")
            print(json.dumps(tasks, ensure_ascii=False, indent=2))
        else:
            print("❌ Առաջադրանքներ չեն գտնվել")
        
        print("\n" + "=" * 60)

def main():
    """Հիմնական գործառույթ"""
    print("🎯 Հայերեն առաջադրանքների առանձնացման փորձարկման ծրագիր")
    print("=" * 70)
    
    while True:
        print("\n📋 Ընտրեք գործողությունը:")
        print("1. 🧪 Ավտոմատ փորձարկում (օրինակներով)")
        print("2. 📝 Ձեր տեքստի մուտքագրում")
        print("3. ❌ Ելք")
        
        choice = input("\nՁեր ընտրությունը (1-3): ").strip()
        
        if choice == "1":
            test_armenian_task_extraction()
        
        elif choice == "2":
            print("\n📝 Մուտքագրեք հայերեն տեքստը:")
            text = input().strip()
            if text:
                extractor = SimpleArmenianTaskExtractor()
                tasks = extractor.extract_tasks(text)
                
                if tasks:
                    print(f"\n✅ Գտնվել է {len(tasks)} առաջադրանք:")
                    print(extractor.create_task_list(tasks))
                else:
                    print("❌ Առաջադրանքներ չեն գտնվել տեքստում")
            else:
                print("❌ Տեքստը դատարկ է")
        
        elif choice == "3":
            print("👋 Ցտեսություն!")
            break
        
        else:
            print("❌ Անվավեր ընտրություն, փորձեք կրկին")

if __name__ == "__main__":
    main()

