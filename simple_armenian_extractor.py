#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Հայերեն տեքստից առաջադրանքների առանձնացնող պարզեցված տարբերակ
Simplified Armenian Task Extractor (Text Input Only)
"""

import json
import re
from datetime import datetime, timedelta
from typing import List, Dict, Any
import os

class SimpleArmenianTaskExtractor:
    """Հայերեն տեքստից առաջադրանքների առանձնացնող պարզեցված դաս"""
    
    def __init__(self):
        self.task_keywords = {
            'սովորել': [
                'սովորել', 'կարդալ', 'ուսումնասիրել', 'հասկանալ', 'դասին մասնակցել',
                'գրել', 'կրկնել', 'հիշել', 'պատրաստվել', 'լուծել', 'պարապել', 
                'քննություն հանձնել', 'տնային անել', 'վերլուծել', 'ստեղծել', 'նախագծել', 
                'ծրագրել', 'կառուցել', 'հավաքել', 'դաս', 'դասախոս', 'փորձաքննություն', 
                'համալսարան', 'դպրոց', 'պարապմունք'
            ],
            'գնալ': [
                'գնալ', 'այցելել', 'հետևել', 'մասնակցել', 'մարզասրահ գնալ', 'բանկ հաշիվ բացելու',
                'ճանապարհվել', 'ուղևորվել', 'շարժվել', 'դուրս գալ', 'գալ', 'բարձրանալ', 
                'իջնալ', 'ներկայանալ', 'ուղեկցել', 'շտապել', 'աշխատավայր', 'սուպերմարկետ', 
                'խանութ', 'բանկ', 'դեղատուն', 'շուկա', 'հիվանդանոց', 'ավտոբուս', 'գնացք', 
                'մեքենա', 'տատիկ', 'պապիկ', 'բարեկամ', 'ընկեր', 'հյուր գնալ'
            ],
            'անել': [
                'անել', 'կատարել', 'իրականացնել', 'ավարտել', 'գնումներ անել', 'ներկայացնեմ', 'ստեղծեմ',
                'կազմակերպել', 'մշակել', 'պատրաստել', 'ստուգել', 'գրանցել', 'փորձել', 
                'ներկայացնել', 'բեռնել', 'թարմացնել', 'գրել', 'ստեղծել', 'շտկել', 'հավաքել', 'միացնել',
                'փոխանցել', 'աշխատանք', 'հաշվետվություն', 'զեկույց', 'նախագիծ', 'ներկայացում', 
                'կոնֆերանս', 'խորհրդակցություն', 'նախնական', 'սկզբնական', 'վերջնական', 'վերջին'
            ],
            'հանդիպում': [
                'տեսնեմ', 'տեսնել', 'հանդիպեմ', 'հանդիպել', 'զանգել', 'խոսել', 
                'կապվել', 'քննարկել', 'այցելել', 'միասին լինել', 'հանդիպում', 'ծննդյան օր', 
                'հարսանիք', 'տարեդարձ', 'ընտանիք'
            ],
            'հանգստանալ': [
                'քնել', 'քնության գնալ', 'հանգստանալ', 'արձակուրդ գնալ', 'հանգստի գնալ',
                'պառկել', 'պառկել հանգստանալու', 'լիցքաթափվել', 'զբոսնել', 'ճամփորդել', 
                'ճանապարհորդել', 'շրջել', 'ուրախանալ', 'խաղալ', 'վայելել', 
                'դիտել', 'լսել', 'ամռանը', 'աշնանը', 'ձմռանը', 'գարնանը', 'տոներին', 'արձակուրդին'
            ],
            'ճանապարհորդություն': ['ճամփորդել', 'ուղևորվել', 'գնալ Սևան']
        }
        
        self.time_keywords = {
            'այսօր': 0, 'այսօրվա': 0, 'առավոտյան': 0, 'երեկոյան': 0,
            'վաղը': 1, 'վաղվա': 1,
            'այս շաբաթ': 7, 'մեկ շաբաթ': 7, 'երկու շաբաթ': 14, 'մյուս շաբաթ': 7,
            'մեկ ամիս': 30, 'երկու ամիս': 60,
            'ամռանը': 'summer', 'ձմռանը': 'winter', 'գարնանը': 'spring', 'աշնանը': 'autumn',
            'ապագայում': 'future',
            # Նոր ժամանակային բանալի բառեր
            'հիմա': 0, 'շուտով': 1, 'անմիջապես': 0, 'արդեն': 0, 'վերջում': 30, 'հետո': 1, 'նախքան': -1, 'մինչ': 7, 'նախ': 0, 'նախևառաջ': 0,
            'առավոտյան': 0, 'կեսօրին': 0, 'երեկոյան': 0, 'գիշերը': 0,
            'վաղ առավոտյան': 0, 'մի քանի ժամից': 0, 'կես ժամից': 0, 'մի փոքր հետո': 1,
            'հաջորդ շաբաթ': 7, 'հաջորդ ամսին': 30, 'հաջորդ տարի': 365, 'անցյալ տարի': -365,
            'մի քանի օրից': 3, 'օրեր հետո': 7, 'շաբաթներ հետո': 14, 'ամիսներ հետո': 30,
            'միշտ': 0, 'ամեն օր': 0, 'ամեն շաբաթ': 7, 'ամեն ամիս': 30, 'մշտապես': 0,
            'տոներին': 7, 'արձակուրդին': 14
        }
        
        self.priority_keywords = {
            'առաջինը': 1, 'երկրորդը': 2, 'երրորդը': 3, 'հաջորդը': 3, 'վերջում': 5, 'վերջապես': 5,
            'կարևոր': 1, 'շտապ': 1, 'անհետաձգելի': 1, 'անպայման': 1, 'պարտադիր': 1,
            # Նոր առաջնահերթության բանալի բառեր
            'նախ': 1, 'նախևառաջ': 1, 'սկզբում': 1, 'նախնական': 1, 'սկզբնական': 1,
            'հետո': 3, 'վերջնական': 5, 'վերջին': 5, 'ամենավերջում': 5,
            'անշուշտ': 1, 'առանց ուշացնելու': 1,
            'գլխավոր': 1, 'առաջնային': 1, 'առաջին հերթին': 1,
            'կարևորագույն': 1, 'առաջնահերթ': 1, 'հիմնական': 2
        }

    def extract_tasks(self, text: str) -> List[Dict[str, Any]]:
        """Տեքստից առաջադրանքների առանձնացում"""
        tasks = []
        
        # Տեքստը նախադասությունների բաժանում
        sentences = self._split_into_sentences(text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence or len(sentence) < 5:
                continue
                
            task = self._analyze_sentence(sentence)
            if task:
                if not self._is_duplicate_task(task, tasks):
                    tasks.append(task)
        
        # Եթե առաջադրանքներ չեն գտնվել, փորձել ավելի մանր բաժանում
        if not tasks:
            tasks = self._extract_tasks_fallback(text)
            unique_tasks = []
            for task in tasks:
                if not self._is_duplicate_task(task, unique_tasks):
                    unique_tasks.append(task)
            tasks = unique_tasks
        
        # Առաջնահերթության համաձայն դասավորում
        tasks.sort(key=lambda x: x['priority'])
        
        return tasks
    
    def _is_duplicate_task(self, new_task: Dict[str, Any], existing_tasks: List[Dict[str, Any]]) -> bool:
        """Ստուգել, թե արդյոք առաջադրանքը կրկնվում է"""
        new_desc = new_task['description'].lower().strip()
        
        for existing_task in existing_tasks:
            existing_desc = existing_task['description'].lower().strip()
            
            if new_desc == existing_desc:
                return True
            
            if self._similarity(new_desc, existing_desc) > 0.7:
                return True
        
        return False
    
    def _similarity(self, text1: str, text2: str) -> float:
        """Հաշվել երկու տեքստերի նմանությունը"""
        words1 = set(text1.split())
        words2 = set(text2.split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union)
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Տեքստը նախադասությունների բաժանում - ավելի ճշգրիտ մեթոդ"""
        # Սկսել պարզ բաժանումից
        sentences = re.split(r'[.!?։]+', text)
        
        # Ավելի մանր բաժանում կապակցություններով
        refined_sentences = []
        for sentence in sentences:
            if not sentence.strip():
                continue
            
            # Բաժանել "իսկ", "հետո", "վերջում", "ապագայում" կապակցություններով
            parts = re.split(r'\s+(?:իսկ|հետո|վերջում|ապագայում|նախ|նախևառաջ|սկզբում|վերջապես|անմիջապես|շուտով|արդեն|նախքան|մինչ|մի փոքր հետո|մշտապես|միշտ|ամեն օր|ամեն շաբաթ|ամեն ամիս)\s+', sentence)
            for part in parts:
                part = part.strip()
                if part and len(part) > 5:
                    refined_sentences.append(part)
            
            # Եթե բաժանում չի տեղի ունեցել, ավելացնել ամբողջ նախադասությունը
            if len(parts) == 1:
                refined_sentences.append(sentence.strip())
        
        return refined_sentences

    def _extract_tasks_fallback(self, text: str) -> List[Dict[str, Any]]:
        """Առաջադրանքների առանձնացման պահուստ մեթոդ"""
        tasks = []
        
        # Բարելավված նախշեր հայերեն տեքստի համար
        task_patterns = [
            r'պետք է ([^.!?։]+?)(?:[.!?։]|$|իսկ|հետո|վերջում|ապագայում)',
            r'ուզում եմ ([^.!?։]+?)(?:[.!?։]|$|իսկ|հետո|վերջում|ապագայում)',
            r'պլանավորում եմ ([^.!?։]+?)(?:[.!?։]|$|իսկ|հետո|վերջում|ապագայում)',
            r'([^.!?։]+?)(?:սովորել|կարդալ|անել|կատարել|գնալ|մասնակցել|բացելու|անեմ|ներկայացնեմ|տեսնեմ|ստեղծեմ)',
            # Նոր նախշեր
            r'([^.!?։]+?)(?:աշխատավարձ|հաշվետվություն|ընկերներ|գիրք|բլոգ)',
        ]
        
        for pattern in task_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                description = match.group(1).strip()
                if description and len(description) > 3:
                    if not any(task['description'] == description for task in tasks):
                        task = self._create_task_from_description(description, text)
                        if task:
                            tasks.append(task)
        
        return tasks

    def _create_task_from_description(self, description: str, full_text: str) -> Dict[str, Any]:
        """Առաջադրանքի ստեղծում նկարագրությունից"""
        description_lower = description.lower()
        
        # Առաջնահերթության որոշում
        priority = 5  # Լռելյայն ցածր առաջնահերթություն
        
        for keyword, value in self.priority_keywords.items():
            if keyword in description_lower:
                priority = value
                break
        
        # Ժամանակի որոշում
        time_info = self._extract_time_info(description)
        
        # Առաջադրանքի տեսակի որոշում
        task_type = self._determine_task_type(description_lower)
        
        return {
            'description': description,
            'type': task_type,
            'priority': priority,
            'time_info': time_info,
            'original_sentence': description,
            'created_at': datetime.now().isoformat()
        }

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
                elif value == 'future':
                    time_info['future'] = True
                    time_info['description'] = 'ապագայում'
                else:  # սեզոններ
                    time_info['season'] = value
                    time_info['year'] = datetime.now().year
        
        return time_info

    def _determine_task_type(self, sentence: str) -> str:
        """Առաջադրանքի տեսակի որոշում"""
        sentence_lower = sentence.lower()
        
        # Բարելավված տեսակի որոշում
        if any(word in sentence_lower for word in ['սովորել', 'կարդալ', 'ուսումնասիրել', 'հասկանալ', 'դասին', 'մաթեմաթիկա', 'ֆիզիկա', 'անգլերեն', 'գիրք', 'գրել', 'կրկնել', 'հիշել', 'պատրաստվել', 'լուծել', 'պարապել', 'քննություն հանձնել', 'տնային անել']):
            return 'սովորել'
        elif any(word in sentence_lower for word in ['գնալ', 'այցելել', 'հետևել', 'մասնակցել', 'բանկ', 'մարզասրահ', 'սուպերմարկետ', 'տատիկ', 'Սևան', 'աշխատավարձ', 'ճանապարհվել', 'ուղևորվել', 'շարժվել', 'դուրս գալ', 'բարձրանալ', 'իջնալ', 'ներկայանալ', 'ուղեկցել']):
            return 'գնալ'
        elif any(word in sentence_lower for word in ['անել', 'կատարել', 'իրականացնել', 'ավարտել', 'բացելու', 'գնումներ', 'ներկայացնեմ', 'ստեղծեմ', 'հաշվետվություն', 'բլոգ', 'կազմակերպել', 'մշակել', 'պատրաստել', 'ստուգել', 'գրանցել', 'փորձել', 'ներկայացնել', 'բեռնել', 'թարմացնել', 'գրել', 'ստեղծել', 'շտկել', 'հավաքել', 'միացնել']):
            return 'անել'
        elif any(word in sentence_lower for word in ['տեսնեմ', 'տեսնել', 'հանդիպեմ', 'հանդիպել', 'ընկերներ', 'զանգել', 'խոսել', 'կապվել', 'քննարկել', 'այցելել', 'միասին լինել']):
            return 'հանդիպում'
        elif any(word in sentence_lower for word in ['քնել', 'քնության', 'հանգստանալ', 'արձակուրդ', 'հանգստի', 'պառկել', 'պառկել հանգստանալու', 'լիցքաթափվել', 'զբոսնել', 'ճամփորդել', 'ճանապարհորդել', 'շրջել', 'ուրախանալ', 'խաղալ', 'վայելել', 'դիտել', 'լսել']):
            return 'հանգստանալ'
        elif any(word in sentence_lower for word in ['ճամփորդել', 'ճանապարհորդել']):
            return 'ճանապարհորդություն'
        
        return 'այլ'

    def _extract_task_description(self, sentence: str) -> str:
        """Առաջադրանքի նկարագրության հանում"""
        # Բարելավված նախշեր հայերեն տեքստի համար
        task_patterns = [
            r'պետք է ([^.!?։]+?)(?:[.!?։]|$|իսկ|հետո|վերջում|ապագայում)',
            r'ուզում եմ ([^.!?։]+?)(?:[.!?։]|$|իսկ|հետո|վերջում|ապագայում)',
            r'պլանավորում եմ ([^.!?։]+?)(?:[.!?։]|$|իսկ|հետո|վերջում|ապագայում)',
            r'([^.!?։]+?)(?:սովորել|կարդալ|անել|կատարել|գնալ|մասնակցել|բացելու|անեմ|ներկայացնեմ|տեսնեմ|ստեղծեմ)',
            # Նոր նախշեր
            r'([^.!?։]+?)(?:աշխատավարձ|հաշվետվություն|ընկերներ|գիրք|բլոգ)',
        ]
        
        for pattern in task_patterns:
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                description = match.group(1).strip()
                if description and len(description) > 2:
                    return description
        
        # Եթե նախշերը չեն գտնվել, փորձել գտնել բանալի բառեր
        key_words = [
            'աշխատավարձ', 'հաշվետվություն', 'ընկերներ', 'գիրք', 'բլոգ', 'սովորել', 'կարդալ', 'անել', 'գնալ',
            'կազմակերպել', 'մշակել', 'պատրաստել', 'ստուգել', 'գրանցել', 'փորձել', 'ներկայացնել', 'բեռնել', 
            'թարմացնել', 'գրել', 'ստեղծել', 'շտկել', 'հավաքել', 'միացնել', 'ուսումնասիրել', 'հասկանալ', 
            'դասին', 'մաթեմաթիկա', 'ֆիզիկա', 'անգլերեն', 'ճանապարհվել', 'ուղևորվել', 'շարժվել', 'դուրս գալ', 
            'բարձրանալ', 'իջնալ', 'ուղեկցել', 'զանգել', 'խոսել', 'կապվել', 'քննարկել', 'միասին լինել', 
            'պառկել', 'լիցքաթափվել', 'զբոսնել', 'շրջել', 'ուրախանալ', 'խաղալ', 'վայելել', 'դիտել', 'լսել',
            # Նոր հատուկ սցենարների բառեր
            'վերլուծել', 'նախագծել', 'ծրագրել', 'կառուցել', 'փոխանցել', 'աշխատանք', 'զեկույց', 'նախագիծ', 
            'ներկայացում', 'կոնֆերանս', 'խորհրդակցություն', 'նախնական', 'սկզբնական', 'վերջնական', 'վերջին',
            'դաս', 'դասախոս', 'փորձաքննություն', 'համալսարան', 'դպրոց', 'պարապմունք', 'աշխատավայր', 'սուպերմարկետ',
            'խանութ', 'բանկ', 'դեղատուն', 'շուկա', 'հիվանդանոց', 'ավտոբուս', 'գնացք', 'մեքենա', 'տատիկ', 'պապիկ',
            'բարեկամ', 'ընկեր', 'հյուր գնալ', 'ծննդյան օր', 'հարսանիք', 'տարեդարձ', 'ընտանիք', 'ամռանը', 'աշնանը',
            'ձմռանը', 'գարնանը', 'տոներին', 'արձակուրդին', 'շտապել', 'կարևորագույն', 'առաջնային', 'առաջնահերթ',
            'հիմնական', 'գլխավոր', 'առաջին հերթին', 'անշուշտ', 'առանց ուշացնելու', 'մշտապես', 'միշտ', 'ամեն օր',
            'ամեն շաբաթ', 'ամեն ամիս', 'արդեն', 'նախքան', 'մինչ', 'մի փոքր հետո', 'անցյալ տարի', 'օրեր հետո',
            'շաբաթներ հետո', 'ամիսներ հետո', 'կեսօրին', 'գիշերը', 'վերջնական', 'ամենավերջում'
        ]
        for word in key_words:
            if word in sentence.lower():
                # Գտնել այդ բառը պարունակող մասը
                start = max(0, sentence.lower().find(word) - 20)
                end = min(len(sentence), sentence.lower().find(word) + len(word) + 20)
                return sentence[start:end].strip()
        
        # Եթե ոչինչ չի գտնվել, վերադարձնել ամբողջ նախադասությունը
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
        """Ժամանակի տեղեկատվության ձևաչափում"""
        if not time_info:
            return "Ժամանակ չի նշված"
        
        if 'relative_days' in time_info:
            if time_info['relative_days'] == 0:
                return "այսօր"
            elif time_info['relative_days'] == 1:
                return "վաղը"
            elif time_info['relative_days'] <= 7:
                return f"{time_info['relative_days']} օր հետո"
            elif time_info['relative_days'] <= 14:
                return "այս շաբաթ"
            else:
                return "այս ամիս"
        
        if 'future' in time_info:
            return "ապագայում"
        
        if 'season' in time_info:
            return f"{time_info['season']} {time_info['year']}"
        
        return "Ժամանակ չի նշված"

    def save_tasks_to_file(self, tasks: List[Dict[str, Any]], filename: str = "tasks.json") -> bool:
        """Առաջադրանքները պահպանել JSON ֆայլում"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(tasks, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Սխալ ֆայլը պահպանելիս: {e}")
            return False
