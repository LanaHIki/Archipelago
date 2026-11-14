from BaseClasses import Tutorial, ItemClassification
from Fill import fast_fill
from Utils import local_path
from worlds.LauncherComponents import Component, components, Type, launch as run_client
from worlds.AutoWorld import World, WebWorld
from .Items import *
from .Locations import *
from .Names import RegionName
from .Names import ItemName
from .Names import LocationName
from .Regions import DAYSREGIONS, create_region, connect_regions
from .Rules import *
from .Options import DaysOpts, charRando,goalChoice, startingCharacter

def launch():
    from runpy import run_module
    run_module("worlds.khdays.client.KHDaysClient", run_name="__main__")

def start():
    run_client(launch, name="KH Days Client")

components.append(Component("KH Days Client", func=start, component_type=Type.CLIENT, game_name="KH Days"))

class KHDaysWorld(World):
    game = "KH Days"
    options_dataclass = DaysOpts
    item_name_to_id = {item: item_id for item_id, item in enumerate(V2Items.keys(), 0x250000000)}
    location_name_to_id = {name: daysLocation.locationID for name,daysLocation in all_locations.items()}

    def __init__(self,multiworld: "MultiWorld", player: int):
        super().__init__(multiworld,player)

    def create_item(self,name: str) -> Item:
        if name in V2Prog:
            item_classification = ItemClassification.progression
        elif name in V2Useful:
            item_classification = ItemClassification.useful
        else:
            item_classification = ItemClassification.filler

        created_item = DaysItem(name,item_classification, self.item_name_to_id[name],self.player)

        return created_item
    def generate_early(self):
        self.prepare_mission_unlocks()
        self.prepare_gear_unlocks()
        if self.options.goalchoice == goalChoice.option_SeaSalt_Icecream:
            seaSaltRequired = self.options.seasaltrequired.value
            seaSaltPool = self.options.seasaltpool.value
            if seaSaltRequired > seaSaltPool:
                raise ValueError(f"Icecream required ({seaSaltRequired}) exceeds pool ({seaSaltPool})")

    def prepare_mission_unlocks(self):
        #exclude missions
        available_missions = list(range(1, 92))
        for excluded_mission_name in self.options.excluded_missions.value:
            excluded_mission_number = int(excluded_mission_name.removeprefix("Mission "))
            available_missions.remove(excluded_mission_number)

        #check missions and goal requirement
        included_mission_count = min(self.options.mission_count.value, len(available_missions))
        if included_mission_count == 0:
            raise ValueError("KH Days: at least one mission must be included")
        if self.options.goalchoice == goalChoice.option_Mission_Completed:
            if self.options.missions_required.value > included_mission_count:
                raise ValueError("KH Days: missions_required exceeds the included mission count")

        #get item count to compare
        required_item_count = self.count_mission_pool_items(included_mission_count)
        mission_location_counts = {}
        for mission_number in available_missions:
            mission_region_name = getattr(RegionName, f"Mission{mission_number}")
            mission_location_counts[mission_number] = len(DAYSREGIONS[mission_region_name])

        #checking first if the largest check missions together even create a possible scenario
        largest_location_counts = sorted(mission_location_counts.values(), reverse=True)
        maximum_location_count = sum(largest_location_counts[:included_mission_count])
        if maximum_location_count < required_item_count:
            raise ValueError(f"KH Days: {required_item_count} items need locations, but these settings allow at most {maximum_location_count}")

        #randomly selecting missions for a possible scenario of items filled
        attempt_count = 0
        selected_location_count = 0
        while selected_location_count < required_item_count and attempt_count < 1000:
            selected_missions = self.random.sample(available_missions, included_mission_count)
            selected_location_count = 0
            for mission_number in selected_missions:
                selected_location_count += mission_location_counts[mission_number]
            attempt_count += 1

        if selected_location_count < required_item_count:
            raise ValueError("KH Days: no mission set with enough locations found after 1000 attempts; include more missions")
        self.included_missions = sorted(selected_missions)

    def count_mission_pool_items(self, included_mission_count):
        item_count = 0
        for item_name, item_data in V2Items.items():
            if item_name not in Mission_Table and item_name not in Character_Table:
                if item_name != "Sea Salt Icecream":
                    item_count += item_data.quantity

        starting_mission_unlock_count = 1
        starting_scan_count = 1
        item_count += included_mission_count - starting_mission_unlock_count
        item_count -= starting_scan_count

        if self.options.charrando == charRando.option_Full_Character_Rando:
            for character_data in Character_Table.values():
                item_count += character_data.quantity
            starting_character_unlock_count = 1
            item_count -= starting_character_unlock_count
        if self.options.goalchoice == goalChoice.option_SeaSalt_Icecream:
            item_count += self.options.seasaltpool.value
        return item_count

    def prepare_gear_unlocks(self):
        available_gears = []
        self.gear_bundles = {'Progressive Gear': []}
        for tier_name, tier_gears in GearTiers.items():
            available_gears.extend(tier_gears)
            for gear_count in GearDraws[tier_name]:
                chosen_gears = self.random.sample(available_gears, gear_count)
                for gear_name in chosen_gears:
                    available_gears.remove(gear_name)
                self.gear_bundles['Progressive Gear'].append(dict.fromkeys(chosen_gears, 1))

    #need to organize this cuz it's just growing
    def create_items(self) -> None:
        self.item_quantity_dict = {
            name: data.quantity
            for name, data in V2Items.items()
        }
        #seasalt
        if self.options.goalchoice == goalChoice.option_SeaSalt_Icecream:
            self.item_quantity_dict["Sea Salt Icecream"] = self.options.seasaltpool.value
        elif self.options.goalchoice == goalChoice.option_Mission_Completed:
            self.item_quantity_dict["Sea Salt Icecream"] = 0

        for mission_name, mission_data in Mission_Table.items():
            if mission_data.khDaysID not in self.included_missions:
                self.item_quantity_dict[mission_name] = 0

        #character rando
        if self.options.charrando == charRando.option_Full_Character_Rando:
            for character, charData in Character_Table.items():
                if charData.khDaysID == self.options.startchar.value:
                    characterName = character
                    self.startChar = self.options.startchar.value
               
                
            self.multiworld.push_precollected(self.create_item(characterName))
            self.item_quantity_dict[characterName] -= 1
        #mission set rando
        else:
            self.missionSetRando = {}
            self.startChar = 0
            for char in Character_Table:
                self.item_quantity_dict[char] = 0
            for mission in range(1,92):
                character = self.random.choice(tuple(Character_Table))
                self.missionSetRando[mission] = Character_Table[character].khDaysID

        #starting scan(cuz gear alone in inventory crash game)
        self.scan = Abillity_Table["Scan"].khDaysID   
        self.multiworld.push_precollected(self.create_item("Scan"))
        self.item_quantity_dict["Scan"] -= 1

        set_rules(self)
        self.starting_mission = self.choose_starting_mission()
        starting_mission_unlock_name = getattr(ItemName, f"UnlockMission{self.starting_mission}")
        self.multiworld.push_precollected(self.create_item(starting_mission_unlock_name))
        self.item_quantity_dict[starting_mission_unlock_name] -= 1
        

        #itempool generation(clean up looks a bit dirty)
        itempool = []
        
        for name, quantity in self.item_quantity_dict.items():
            for _ in range(quantity):
                itempool.append(self.create_item(name))
        unfilled_locations = self.multiworld.get_unfilled_locations(self.player)
        remaining_locations = len(unfilled_locations) - len(itempool)

        if remaining_locations < 0:
            raise ValueError(
                f"KH Days: {len(itempool)} items need locations, but included missions provide "
                f"only {len(unfilled_locations)}. Include more missions or reduce the icecream pool."
            )
        for _ in range(remaining_locations):
            itempool.append(self.create_filler())

        self.multiworld.itempool += itempool

    def get_filler_item_name(self):
        return self.random.choice(tuple(Consumable_Table))

    def create_regions(self):
        create_region(self)
        connect_regions(self)

    def choose_starting_mission(self):
        reachable_missions = []
        for mission_number in self.included_missions:
            mission_unlock_name = getattr(ItemName, f"UnlockMission{mission_number}")
            starting_state = self.multiworld.state.copy()
            starting_state.collect(self.create_item(mission_unlock_name), prevent_sweep=True)
            mission_region_name = getattr(RegionName, f"Mission{mission_number}")
            mission_region = self.multiworld.get_region(mission_region_name, self.player)
            if any(location.address is not None and location.can_reach(starting_state)
                   for location in mission_region.locations):
                reachable_missions.append(mission_number)
        if not reachable_missions:
            raise ValueError("KH Days: included missions have no reachable starting checks")
        return self.random.choice(reachable_missions)

    #organize this, this shit is gonna GROWWWWWWWWWWWW
    def fill_slot_data(self):
        startSettings = {}
        startSettings["included_missions"] = self.included_missions
        startSettings["required_mission_clears"] = self.options.missions_required.value
        startSettings["starting_mission"] = self.starting_mission
        startSettings["gear_bundles"] = self.gear_bundles
        startSettings["items"] = {
            str(self.item_name_to_id[name]): {
                "id": data.khDaysID,
                "mission": data.missionUnlock,
                "character": data.characterUnlock,
                "seaSalt" : data.seaSalt,
                "pack": data.pack
            }
            for name, data in V2Items.items()
        }

        startSettings["starting_character"] = self.startChar
        startSettings["Starting Inventory"] = self.scan

        if self.options.charrando == charRando.option_Per_Mission_Rando:
            startSettings["missionSetRando"] = self.missionSetRando

        startSettings["charrando"] = self.options.charrando.value

        startSettings["Goal Choice"] = self.options.goalchoice.value

        if self.options.goalchoice.value == goalChoice.option_SeaSalt_Icecream:
            startSettings["Sea Salt Required"] = self.options.seasaltrequired.value
        return startSettings
