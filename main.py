import random

class Event:
    def __init__(self, id, description, options, weight_func=None, prereq_func=None):
        self.id = id
        self.description = description
        self.options = options  # list of {'text': str, 'effect_func': lambda stats: {'stats': dict, 'add_completed': list}}
        self.weight_func = weight_func  # lambda stats: weight, None for progression
        self.prereq_func = prereq_func  # lambda stats, completed: bool, default always true

    def can_trigger(self, stats, completed):
        if self.prereq_func:
            return self.prereq_func(stats, completed)
        return True

def main():
    # Initialize stats
    stats = {
        'health': 100,  # Physical condition, die if <=0
        'energy': 100,  # Stamina, depletes with actions
        'morale': 60,   # Mental state
        'money': 20,    # Currency
        'debt': 0,      # Negative modifier
        'distance': 0,  # Progress to border (0-100)
        'visibility': 20,  # Noticeability to authorities
        'reputation': 10,  # Known among civilians
        'inventory_slots': 5  # Max items
    }
    inventory = []  # List of items
    relations = {  # Relation levels -10 to 10
        "MarekDriver": 2,
        "LinaMedic": 0,
        "OldTomas": 0,
        "OfficerReznik": -2,
        "KarelSmuggler": -3,
        "YaraTraveler": 1,
        "BanditWolf": -5,
        "PavelClerk": 0,
        "AnyaGuide": 0,
        "TheStranger": 0  # Starts neutral
    }
    completed = set()

    # Define event-based events (random, weighted)
    event_events = [
        Event(
            'meet_friendly_driver',
            "A friendly-looking driver stops. 'Need a ride?' he asks.",
            [
                {'text': "Accept the ride", 'effect_func': lambda s: {'stats': {'distance': random.randint(20, 40), 'energy': 10, 'morale': 5}, 'relations': {'MarekDriver': 2}, 'add_completed': ['accepted_friendly_driver']}},
                {'text': "Decline politely", 'effect_func': lambda s: {'stats': {'morale': -5}}}
            ],
            lambda s: 20 if s['reputation'] < 20 else 10,
            lambda s, c: s['distance'] >= 0 and 'start' in c
        ),
        Event(
            'meet_suspicious_driver',
            "A suspicious driver pulls over. He eyes you warily.",
            [
                {'text': "Get in cautiously", 'effect_func': lambda s: {'stats': {'distance': 15, 'energy': -10, 'morale': -10, 'visibility': 10}, 'relations': {'MarekDriver': -1}, 'add_completed': ['accepted_suspicious_driver']}},
                {'text': "Walk away", 'effect_func': lambda s: {'stats': {'morale': 5}}}
            ],
            lambda s: 15 if s['visibility'] < 30 else 5,
            lambda s, c: s['distance'] >= 0 and 'start' in c
        ),
        Event(
            'friendly_driver_weird',
            "While riding with the friendly driver, you notice something odd about the car's trunk.",
            [
                {'text': "Ask about it", 'effect_func': lambda s: {'stats': {'morale': 5}, 'relations': {'MarekDriver': 1}, 'add_completed': ['investigated_friendly_driver']}},
                {'text': "Ignore it", 'effect_func': lambda s: {'stats': {}, 'add_completed': ['ignored_friendly_driver']}}
            ],
            lambda s: 10,
            lambda s, c: 'accepted_friendly_driver' in c and 'friendly_driver_weird' not in c and s['distance'] > 10
        ),
        Event(
            'suspicious_driver_weird',
            "In the suspicious driver's car, you spot a hidden compartment.",
            [
                {'text': "Point it out", 'effect_func': lambda s: {'stats': {'morale': -10, 'health': -20}, 'relations': {'MarekDriver': -3}, 'add_completed': ['confronted_suspicious_driver']}},
                {'text': "Pretend not to notice", 'effect_func': lambda s: {'stats': {}, 'add_completed': ['ignored_suspicious_driver']}}
            ],
            lambda s: 10,
            lambda s, c: 'accepted_suspicious_driver' in c and 'suspicious_driver_weird' not in c and s['distance'] > 5
        ),
        Event(
            'friendly_driver_consequence',
            "Later, you hear news that the friendly driver was involved in smuggling. Since you investigated, you avoided trouble.",
            [{'text': "Continue", 'effect_func': lambda s: {'stats': {'morale': 10}, 'relations': {'MarekDriver': 2}}}],
            lambda s: 5,
            lambda s, c: 'investigated_friendly_driver' in c and 'friendly_driver_consequence' not in c and s['distance'] > 30
        ),
        Event(
            'suspicious_driver_consequence',
            "Police stop you later, questioning about the suspicious driver. Since you ignored it, they suspect you.",
            [
                {'text': "Explain you knew nothing", 'effect_func': lambda s: {'stats': {'morale': -20}}},
                {'text': "Run", 'effect_func': lambda s: {'stats': {'health': -15, 'distance': 10, 'visibility': 15}}}
            ],
            lambda s: 15,
            lambda s, c: 'ignored_suspicious_driver' in c and 'suspicious_driver_consequence' not in c and s['distance'] > 20
        ),
        Event(
            'find_money',
            "You find some money on the ground near the road.",
            [{'text': "Pick it up", 'effect_func': lambda s: {'stats': {'money': random.randint(10, 30)}}}],
            lambda s: 10 if s['money'] < 30 else 2,
            lambda s, c: s['distance'] >= 0 and 'start' in c
        ),
        Event(
            'rain_storm',
            "A sudden rain storm hits. You're getting wet and cold.",
            [
                {'text': "Find shelter", 'effect_func': lambda s: {'stats': {'health': -5}}},
                {'text': "Keep walking", 'effect_func': lambda s: {'stats': {'health': -15}}}
            ],
            lambda s: 12,
            lambda s, c: s['distance'] >= 0 and 'start' in c
        ),
        Event(
            'find_food',
            "You spot some edible berries or a snack left behind.",
            [{'text': "Eat it", 'effect_func': lambda s: {'stats': {'health': 10}}}],
            lambda s: 8 if s['health'] < 90 else 2,
            lambda s, c: s['distance'] >= 0 and 'start' in c
        ),
        Event(
            'help_stranger',
            "A fellow traveler needs help with their luggage.",
            [
                {'text': "Help them", 'effect_func': lambda s: {'stats': {'trust': 10, 'health': -5}}},
                {'text': "Ignore and continue", 'effect_func': lambda s: {'stats': {}}}
            ],
            lambda s: 10,
            lambda s, c: s['distance'] >= 5
        ),
        Event(
            'meet_truck_driver',
            "A large truck slows down. The driver offers a ride further.",
            [
                {'text': "Hop in the truck", 'effect_func': lambda s: {'stats': {'distance': random.randint(20, 35), 'trust': 5}}},
                {'text': "Politely decline", 'effect_func': lambda s: {'stats': {}}}
            ],
            lambda s: 15 if s['distance'] > 30 else 5,
            lambda s, c: s['distance'] > 20
        ),
        Event(
            'encounter_police',
            "Police patrol the road. They stop and question you.",
            [
                {'text': "Answer truthfully", 'effect_func': lambda s: {'stats': {'trust': -10} if s['trust'] < 0 else {}}},
                {'text': "Lie about your destination", 'effect_func': lambda s: {'stats': {'trust': -5, 'health': -5} if random.random() < 0.3 else {}}}
            ],
            lambda s: 10 if s['trust'] < 0 else 5,
            lambda s, c: s['distance'] > 10
        ),
        Event(
            'animal_attack',
            "A wild animal blocks your path, growling menacingly.",
            [
                {'text': "Try to scare it away", 'effect_func': lambda s: {'stats': {'health': -10} if random.random() < 0.5 else {}}},
                {'text': "Run past it", 'effect_func': lambda s: {'stats': {'health': -5, 'distance': 5}}}
            ],
            lambda s: 7,
            lambda s, c: s['distance'] > 30
        ),
        Event(
            'bandit_ambush',
            "Bandits jump out from the bushes, demanding your money.",
            [
                {'text': "Give them money", 'effect_func': lambda s: {'stats': {'money': -20, 'trust': -10}}},
                {'text': "Fight back", 'effect_func': lambda s: {'stats': {'health': -20, 'money': 0} if random.random() < 0.6 else {'health': -10}}},
                {'text': "Run away", 'effect_func': lambda s: {'stats': {'health': -5, 'distance': 10}}}
            ],
            lambda s: 5 if s['money'] > 10 else 2,
            lambda s, c: s['distance'] > 40
        ),
        Event(
            'meet_smuggler',
            "A shady figure approaches, offering to smuggle you across faster for a fee.",
            [
                {'text': "Pay and follow", 'effect_func': lambda s: {'stats': {'distance': 30, 'money': -30, 'trust': -5}}},
                {'text': "Decline", 'effect_func': lambda s: {'stats': {}}}
            ],
            lambda s: 8 if s['money'] > 25 else 1,
            lambda s, c: s['distance'] > 50
        ),
        Event(
            'broken_vehicle',
            "You see a broken-down vehicle on the road. The driver asks for help.",
            [
                {'text': "Help fix it", 'effect_func': lambda s: {'stats': {'trust': 15, 'health': -5}}},
                {'text': "Ignore and continue", 'effect_func': lambda s: {'stats': {}}}
            ],
            lambda s: 9,
            lambda s, c: s['distance'] > 15
        ),
        Event(
            'sunny_day',
            "The sun is shining brightly, boosting your spirits.",
            [{'text': "Enjoy the moment", 'effect_func': lambda s: {'stats': {'health': 5, 'trust': 5}}}],
            lambda s: 6,
            lambda s, c: s['distance'] >= 0 and 'start' in c
        ),
        Event(
            'lost_wallet',
            "You realize you've lost some money somehow.",
            [{'text': "Accept the loss", 'effect_func': lambda s: {'stats': {'money': -10}}}],
            lambda s: 4 if s['money'] > 10 else 0,
            lambda s, c: s['distance'] >= 0 and 'start' in c
        ),
        Event(
            'kind_stranger',
            "A kind stranger offers you food and water.",
            [{'text': "Accept gratefully", 'effect_func': lambda s: {'stats': {'health': 15, 'trust': 10}}}],
            lambda s: 10 if s['health'] < 80 else 3,
            lambda s, c: s['distance'] > 10
        ),
        Event(
            'road_block',
            "The road is blocked by fallen trees. You need to find a way around.",
            [
                {'text': "Climb over", 'effect_func': lambda s: {'stats': {'health': -10, 'distance': 5}}},
                {'text': "Go around", 'effect_func': lambda s: {'stats': {'distance': 10, 'trust': -5}}}
            ],
            lambda s: 6,
            lambda s, c: s['distance'] > 25
        ),
        Event(
            'mysterious_package',
            "You find a package on the road. It might contain something useful.",
            [
                {'text': "Open it", 'effect_func': lambda s: {'stats': {'money': 20} if random.random() < 0.7 else {'health': -10}}},
                {'text': "Leave it", 'effect_func': lambda s: {'stats': {}}}
            ],
            lambda s: 5,
            lambda s, c: s['distance'] >= 0 and 'start' in c
        ),
        Event(
            'tired_hiker',
            "You meet a tired hiker who shares stories of the road ahead.",
            [
                {'text': "Listen and learn", 'effect_func': lambda s: {'stats': {'trust': 10}}},
                {'text': "Continue on", 'effect_func': lambda s: {'stats': {}}}
            ],
            lambda s: 8,
            lambda s, c: s['distance'] > 20
        ),
        Event(
            'night_falls',
            "Night is falling. You need to decide whether to camp or walk in the dark.",
            [
                {'text': "Camp", 'effect_func': lambda s: {'stats': {'health': 10}}},
                {'text': "Walk on", 'effect_func': lambda s: {'stats': {'health': -15, 'distance': 10}}}
            ],
            lambda s: 9 if s['health'] > 50 else 15,
            lambda s, c: s['distance'] >= 0 and 'start' in c
        ),
        Event(
            'river_crossing',
            "A river blocks your path. You need to cross it.",
            [
                {'text': "Swim across", 'effect_func': lambda s: {'stats': {'health': -20, 'distance': 15} if random.random() < 0.5 else {'distance': 15}}},
                {'text': "Find a bridge", 'effect_func': lambda s: {'stats': {'distance': 10}}}
            ],
            lambda s: 7,
            lambda s, c: s['distance'] > 30
        )
    ]

    # Define progression-based events (triggered by distance)
    progression_events = [
        Event(
            'start',
            "You decide to escape the dictatorship by hitchhiking to the border. You stand by the road with a sign.",
            [{'text': "Start your journey", 'effect_func': lambda s: {'stats': {'distance': 5}}}],
            prereq_func=lambda s, c: s['distance'] == 0 and 'start' not in c
        ),
        Event(
            'village_outskirts',
            "You reach the outskirts of a small village. People are wary but some offer help.",
            [
                {'text': "Ask for directions", 'effect_func': lambda s: {'stats': {'reputation': 5}}},
                {'text': "Sneak past", 'effect_func': lambda s: {'stats': {}}}
            ],
            prereq_func=lambda s, c: s['distance'] >= 15 and 'village_outskirts' not in c
        ),
        Event(
            'enter_village',
            "Entering the village, you see an inn and a market.",
            [
                {'text': "Visit the inn", 'effect_func': lambda s: {'stats': {'health': 20, 'energy': 20, 'money': -10}, 'relations': {'OldTomas': 2}}},
                {'text': "Go to the market", 'effect_func': lambda s: {'stats': {'money': -5, 'reputation': 5}}},
                {'text': "Continue through", 'effect_func': lambda s: {'stats': {}}}
            ],
            prereq_func=lambda s, c: s['distance'] >= 20 and 'enter_village' not in c
        ),
        Event(
            'forest_entrance',
            "You enter a dense forest. The path is unclear.",
            [
                {'text': "Follow the main path", 'effect_func': lambda s: {'stats': {'distance': 5}}},
                {'text': "Take a shortcut", 'effect_func': lambda s: {'stats': {'distance': 10, 'health': -10} if random.random() < 0.5 else {'distance': 15}}}
            ],
            prereq_func=lambda s, c: s['distance'] >= 35 and 'forest_entrance' not in c
        ),
        Event(
            'checkpoint_encounter',
            "You approach a checkpoint. Guards are checking vehicles.",
            [
                {'text': "Try to sneak past", 'effect_func': lambda s: {'stats': {'distance': 10, 'health': -20, 'visibility': 20} if random.random() < 0.5 else {'distance': 10}}},
                {'text': "Wait for a truck", 'effect_func': lambda s: {'stats': {'distance': 15, 'reputation': 5}, 'relations': {'OfficerReznik': -1}}}
            ],
            prereq_func=lambda s, c: s['distance'] >= 60 and 'checkpoint_encounter' not in c
        ),
        Event(
            'border_village',
            "You arrive at a village near the border. Tension is high.",
            [
                {'text': "Talk to locals", 'effect_func': lambda s: {'stats': {'reputation': 10, 'money': -5}, 'relations': {'AnyaGuide': 3}}},
                {'text': "Stay quiet", 'effect_func': lambda s: {'stats': {}}}
            ],
            prereq_func=lambda s, c: s['distance'] >= 80 and 'border_village' not in c
        ),
        Event(
            'final_crossing',
            "You see the border gate ahead. Freedom is close.",
            [
                {'text': "Approach the gate", 'effect_func': lambda s: {'stats': {'distance': 100 - s['distance']}}}
            ],
            prereq_func=lambda s, c: s['distance'] >= 95 and 'final_crossing' not in c
        )
    ]

    print("Welcome to the Hitchhiking Escape Game!")
    print("Try to reach the border while managing your health, money, and trust.")
    print()

    while True:
        # Check win/lose conditions
        if stats['health'] <= 0:
            print("You have died. Game over.")
            break
        if stats['distance'] >= 100:
            print("You have reached the border! You are free!")
            break
        if stats['energy'] <= 0:
            print("You collapse from exhaustion. Game over.")
            break
        if stats['debt'] > 100:
            print("Overwhelmed by debt, you are forced to turn back. Game over.")
            break

        # Check for progression event
        triggered_progression = None
        for p in progression_events:
            if p.can_trigger(stats, completed):
                triggered_progression = p
                break

        if triggered_progression:
            event = triggered_progression
        else:
            # Get available event-based events
            available_events = [e for e in event_events if e.can_trigger(stats, completed)]
            if not available_events:
                print("No more events available. You are stuck. Game over.")
                break

            # Calculate weights
            weights = [e.weight_func(stats) for e in available_events]
            total_weight = sum(weights)

            # Select event
            if total_weight == 0:
                event = random.choice(available_events)
            else:
                r = random.uniform(0, total_weight)
                cum_weight = 0
                for e, w in zip(available_events, weights):
                    cum_weight += w
                    if r <= cum_weight:
                        event = e
                        break

        # Present event
        print(event.description)
        for i, option in enumerate(event.options):
            print(f"{i+1}. {option['text']}")
        print()

        # Get user choice
        while True:
            try:
                choice = int(input("Choose an option (number): ")) - 1
                if 0 <= choice < len(event.options):
                    break
                else:
                    print("Invalid choice. Try again.")
            except ValueError:
                print("Please enter a number.")

        # Apply effects
        changes = event.options[choice]['effect_func'](stats)
        stat_changes = changes.get('stats', {})
        for stat, change in stat_changes.items():
            stats[stat] += change
        rel_changes = changes.get('relations', {})
        for char, change in rel_changes.items():
            relations[char] += change
        add_completed = changes.get('add_completed', [])
        completed.update(add_completed)

        # Mark as completed
        completed.add(event.id)

        # Show stats
        print("\nCurrent stats:")
        for stat, value in stats.items():
            print(f"{stat.capitalize()}: {value}")
        print(f"Inventory: {inventory} ({len(inventory)}/{stats['inventory_slots']} slots)")
        print(f"Relations: {relations}")
        print("-" * 20)

if __name__ == "__main__":
    main()
