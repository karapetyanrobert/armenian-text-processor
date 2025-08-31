#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Հայերեն առաջադրանքների առանձնացման բարդ օրինակի փորձարկում
Complex Armenian Task Extraction Test
"""

from simple_armenian_extractor import SimpleArmenianTaskExtractor

def test_complex_armenian_text():
    """Բարդ հայերեն տեքստի փորձարկում"""
    
    # Ստեղծել extractor-ը
    extractor = SimpleArmenianTaskExtractor()
    
    # Բարդ հայերեն տեքստ՝ բազմաթիվ առաջադրանքներով
    complex_text = """
    Այս շաբաթ պարտադիր պետք է գնամ համալսարան դասախոսին հանդիպելու և նախագիծ ներկայացնելու:
    Նախևառաջ պետք է վերլուծեմ գրքից կեսը և պատրաստվեմ քննությանը:
    Հաջորդ շաբաթ ուզում եմ գնալ տատիկիս տուն հյուր, իսկ վերջում պետք է կազմակերպեմ ընկերների հետ հանդիպում:
    Ամռանը պլանավորում եմ ճամփորդել Սևան և ստեղծել իմ սեփական բլոգը:
    Այսօր անմիջապես պետք է գնամ բանկ հաշիվ բացելու և գնումներ անել սուպերմարկետում:
    Կեսօրին պետք է հանդիպեմ աշխատանքի վայրում և ներկայացնեմ հաշվետվությունը:
    Գիշերը ուզում եմ հանգստանալ և դիտել ֆիլմ:
    Վաղ առավոտյան պետք է շտապեմ դեղատուն գնալու:
    Անցյալ տարի միշտ ուշացնում էի առաջադրանքները, բայց այս տարի ամեն օր պետք է աշխատեմ:
    """
    
    print("🎯 Բարդ հայերեն տեքստի փորձարկում")
    print("=" * 60)
    print("📝 Մուտքագրված տեքստը:")
    print(f"   {complex_text.strip()}")
    print()
    
    print("🔍 Առանձնացվում են առաջադրանքները...")
    
    # Առանձնացնել առաջադրանքները
    tasks = extractor.extract_tasks(complex_text)
    
    if tasks:
        print(f"✅ Հաջողությամբ առանձնացվել է {len(tasks)} առաջադրանք")
        print()
        
        print("📋 Առաջադրանքների ցուցակ:")
        print()
        
        # Ցուցադրել առաջադրանքները
        for i, task in enumerate(tasks, 1):
            print(f"{i}. {task['description']}")
            print(f"   Տեսակ: {task['type']}")
            print(f"   Առաջնահերթություն: {task['priority']}")
            print(f"   Ժամանակ: {task['time_info']}")
            print(f"   Բնօրինակ: {task['original_sentence']}")
            print()
        
        print("🔧 JSON ձևաչափ:")
        import json
        print(json.dumps(tasks, ensure_ascii=False, indent=2))
        
        # Ցուցադրել առաջադրանքները ըստ առաջնահերթության
        print("\n🎯 Առաջադրանքները ըստ առաջնահերթության:")
        priority_groups = {}
        for task in tasks:
            priority = task['priority']
            if priority not in priority_groups:
                priority_groups[priority] = []
            priority_groups[priority].append(task)
        
        for priority in sorted(priority_groups.keys()):
            priority_name = "🔴 Բարձր" if priority <= 2 else "🟡 Միջին" if priority <= 4 else "🟢 Ցածր"
            print(f"\n{priority_name} (Priority {priority}):")
            for task in priority_groups[priority]:
                print(f"  • {task['description']} ({task['type']})")
        
        # Ցուցադրել առաջադրանքները ըստ տեսակի
        print("\n🏷️ Առաջադրանքները ըստ տեսակի:")
        type_groups = {}
        for task in tasks:
            task_type = task['type']
            if task_type not in type_groups:
                type_groups[task_type] = []
            type_groups[task_type].append(task)
        
        for task_type in type_groups.keys():
            print(f"\n{task_type.upper()}:")
            for task in type_groups[task_type]:
                print(f"  • {task['description']}")
        
    else:
        print("❌ Առաջադրանքներ չեն գտնվել")
    
    return tasks

if __name__ == "__main__":
    test_complex_armenian_text()
