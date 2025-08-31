#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Հայերեն առաջադրանքների առանձնացման ցուցադրում
Demo script for Armenian task extraction
"""

from simple_armenian_extractor import SimpleArmenianTaskExtractor
import json

def demo_armenian_task_extraction():
    """Հայերեն առաջադրանքների առանձնացման ցուցադրում"""
    print("🎯 Հայերեն առաջադրանքների առանձնացման ցուցադրում")
    print("=" * 70)
    
    # Օրինակ տեքստ (ձեր տված օրինակը)
    example_text = """Ես այսօր ունեմ 3 կարևոր առաջադրանք առաջինը պետք է անեմ մաթեմաթիկան իսկ դրանից հետո ֆիզիկան իսկ վերջում անգլերեն իսկ վաղը պետք է գնամ տատիկիս տուն մեկ շաբաթ անց պետք է քնության լինեմ իսկ ընդհանրապես պլանավորում եմ հաջորդ տարի ամռանը հանգստանալ"""
    
    print(f"📝 Օրինակ տեքստ:")
    print(f"   {example_text}")
    print("\n" + "=" * 70)
    
    # Առաջադրանքների առանձնացում
    extractor = SimpleArmenianTaskExtractor()
    tasks = extractor.extract_tasks(example_text)
    
    if tasks:
        print(f"\n✅ Գտնվել է {len(tasks)} առաջադրանք:")
        print(extractor.create_task_list(tasks))
        
        # JSON տեսքով ցուցադրում
        print("\n📄 JSON տեսքով:")
        print(json.dumps(tasks, ensure_ascii=False, indent=2))
        
        # Առաջադրանքների վերլուծություն
        print("\n🔍 Առաջադրանքների վերլուծություն:")
        print("-" * 40)
        
        high_priority = [t for t in tasks if t['priority'] <= 2]
        medium_priority = [t for t in tasks if 3 <= t['priority'] <= 4]
        low_priority = [t for t in tasks if t['priority'] >= 5]
        
        print(f"🔴 Բարձր առաջնահերթություն ({len(high_priority)}):")
        for task in high_priority:
            print(f"   • {task['description']} ({task['type']})")
        
        print(f"\n🟡 Միջին առաջնահերթություն ({len(medium_priority)}):")
        for task in medium_priority:
            print(f"   • {task['description']} ({task['type']})")
        
        print(f"\n🟢 Ցածր առաջնահերթություն ({len(low_priority)}):")
        for task in low_priority:
            print(f"   • {task['description']} ({task['type']})")
        
        # Ժամանակի վերլուծություն
        print("\n⏰ Ժամանակի վերլուծություն:")
        print("-" * 40)
        
        today_tasks = [t for t in tasks if t['time_info'].get('relative_days') == 0]
        tomorrow_tasks = [t for t in tasks if t['time_info'].get('relative_days') == 1]
        week_tasks = [t for t in tasks if t['time_info'].get('relative_days') == 7]
        season_tasks = [t for t in tasks if 'season' in t['time_info']]
        
        if today_tasks:
            print(f"📅 Այսօր ({len(today_tasks)}):")
            for task in today_tasks:
                print(f"   • {task['description']}")
        
        if tomorrow_tasks:
            print(f"\n📅 Վաղը ({len(tomorrow_tasks)}):")
            for task in tomorrow_tasks:
                print(f"   • {task['description']}")
        
        if week_tasks:
            print(f"\n📅 Մեկ շաբաթ հետո ({len(week_tasks)}):")
            for task in week_tasks:
                print(f"   • {task['description']}")
        
        if season_tasks:
            print(f"\n📅 Սեզոնային ({len(season_tasks)}):")
            for task in season_tasks:
                season = task['time_info']['season']
                year = task['time_info']['year']
                print(f"   • {task['description']} ({season} {year})")
        
    else:
        print("❌ Առաջադրանքներ չեն գտնվել")
    
    print("\n" + "=" * 70)
    print("✨ Ցուցադրումը ավարտվեց!")

if __name__ == "__main__":
    demo_armenian_task_extraction()

