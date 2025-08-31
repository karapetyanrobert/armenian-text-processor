#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Փորձարկում օգտատիրոջ օրինակ տեքստի հետ
Test with user's specific example text
"""

from simple_armenian_extractor import SimpleArmenianTaskExtractor
import json

def test_user_example():
    print("🎯 Օգտատիրոջ օրինակ տեքստի փորձարկում")
    print("=" * 60)
    
    # Օգտատիրոջ օրինակ տեքստը
    example_text = """այս շաբաթ պարտադիր պետք է գնամ աշխատավարձ ներկայացնեմ հաշվետվություն դրանից հետո ուզում եմ տեսնել ընկերներիս վերջում պետք է կարդամ գրքից կեսը ապագայում ուզում եմ ստեղծել իմ սեփական բլոգը"""
    
    print(f"📝 Մուտքագրված տեքստը:")
    print(f"   {example_text}")
    print()
    
    # Ստեղծում ենք extractor-ը
    extractor = SimpleArmenianTaskExtractor()
    
    # Առանձնացնում ենք առաջադրանքները
    print("🔍 Առանձնացվում են առաջադրանքները...")
    tasks = extractor.extract_tasks(example_text)
    
    if tasks:
        print(f"✅ Հաջողությամբ առանձնացվել է {len(tasks)} առաջադրանք")
        print()
        
        # Ցուցադրում ենք առաջադրանքները
        print("📋 Առաջադրանքների ցուցակ:")
        for i, task in enumerate(tasks, 1):
            print(f"\n{i}. {task['description']}")
            print(f"   Տեսակ: {task['type']}")
            print(f"   Առաջնահերթություն: {task['priority']}")
            print(f"   Ժամանակ: {task['time_info']}")
            print(f"   Բնօրինակ: {task['original_sentence']}")
        
        print()
        print("🔧 JSON ձևաչափ:")
        print(json.dumps(tasks, ensure_ascii=False, indent=2))
        
        # Ստուգում ենք առաջադրանքների որակը
        print()
        print("📊 Առաջադրանքների վերլուծություն:")
        
        # Առաջնահերթության վերլուծություն
        high_priority = [t for t in tasks if t['priority'] <= 2]
        medium_priority = [t for t in tasks if 3 <= t['priority'] <= 4]
        low_priority = [t for t in tasks if t['priority'] >= 5]
        
        print(f"   🔴 Բարձր առաջնահերթություն: {len(high_priority)}")
        print(f"   🟡 Միջին առաջնահերթություն: {len(medium_priority)}")
        print(f"   🟢 Ցածր առաջնահերթություն: {len(low_priority)}")
        
        # Ժամանակի վերլուծություն
        today_tasks = [t for t in tasks if t['time_info'] and 'date' in t['time_info'] and t['time_info']['relative_days'] == 0]
        tomorrow_tasks = [t for t in tasks if t['time_info'] and 'date' in t['time_info'] and t['time_info']['relative_days'] == 1]
        week_tasks = [t for t in tasks if t['time_info'] and 'date' in t['time_info'] and 1 < t['time_info']['relative_days'] <= 7]
        
        print(f"   📅 Այսօր: {len(today_tasks)}")
        print(f"   📅 Վաղը: {len(tomorrow_tasks)}")
        print(f"   📅 Այս շաբաթ: {len(week_tasks)}")
        
    else:
        print("❌ Առաջադրանքներ չեն գտնվել")

if __name__ == "__main__":
    test_user_example()
