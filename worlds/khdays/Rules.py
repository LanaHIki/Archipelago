
from worlds.generic.Rules import set_rule
from .Items import MagPacks, Character_Table
from .Names import RegionName
from .Names import ItemName
from .Options import goalChoice, charRando
from .Names import LocationName
def set_rules(world):
    for mission in world.included_missions:
        name = getattr(RegionName, f"Mission{mission}")
        item = getattr(ItemName, f"UnlockMission{mission}")
        region = world.multiworld.get_region(name, world.player)

        set_rule(
            region.entrances[0],
            lambda state, item=item: state.has(item, world.player)
        )

    completed = [
        f"Completed Mission {mission}"
        for mission in world.included_missions
    ]
    checks = RulesChests()
    checks.chestRuleCheck(world)
    bosses = RulesBosses()
    bosses.bossRuleCheck(world)
    missions = RulesMissions()
    if world.options.charrando == charRando.option_Per_Mission_Rando and 4 in world.included_missions:
        missions.mission4Character = world.missionSetRando[4]
    missions.missionRuleCheck(world)
    goal = world.multiworld.get_region(RegionName.DefeatRiku, world.player)

    if world.options.goalchoice == goalChoice.option_Mission_Completed:
        set_rule(
            goal.entrances[0],
            lambda state: sum(
                state.has(name, world.player) for name in completed
            ) >= world.options.missions_required.value
        )

    if world.options.goalchoice == goalChoice.option_SeaSalt_Icecream:
        set_rule(
            goal.entrances[0],
            lambda state: state.has(ItemName.SeaSaltIceCream, world.player, world.options.seasaltrequired.value)
            )
    world.multiworld.completion_condition[world.player] = (
        lambda state: state.has("Victory", world.player)
    )


class RulesMissions:
    mission4Character = None

    def mission4Check(self, state, player):
        unlocked = state.has_any(Character_Table.keys() - {ItemName.UnlockCharacterRoxas}, player)
        if self.mission4Character is not None:
            unlocked = self.mission4Character != 0
        attackMagic = state.has_any(MagPacks.keys() - {"Cure bundle", "Cura bundle", "Curaga bundle"}, player)
        return unlocked or attackMagic

    def mission10Check(self, state, player):
        return state.has_any(("Cure bundle", "Cura bundle", "Curaga bundle"), player)

    def mission71Check(self, state, player):
        return state.has_any(("Cure bundle", "Cura bundle", "Curaga bundle"), player)

    def missionRuleCheck(self, world):
        location_rules = {
            LocationName.Mission4Clear: self.mission4Check,
            LocationName.Mission4Clear2: self.mission4Check,
            LocationName.Mission4Clear3: self.mission4Check,
            LocationName.Mission10Clear: self.mission10Check,
            LocationName.Mission10Clear2: self.mission10Check,
            LocationName.Mission10Clear3: self.mission10Check,
            LocationName.Mission71Clear: self.mission71Check,
            LocationName.Mission71Clear2: self.mission71Check,
            LocationName.Mission71Clear3: self.mission71Check,
        }
        for location in world.multiworld.get_locations(world.player):
            if location.name in location_rules:
                rule = location_rules[location.name]
                set_rule(location, lambda state, rule=rule: rule(state, world.player))


class RulesBosses:
    def antlionCheck(self, state, player):
        gears = state.has("Progressive Gear", player, 5)
        magic = state.has_any(MagPacks, player)
        return gears and magic

    def infernalEngineCheck(self, state, player):
        gears = state.has("Progressive Gear", player, 5)
        magic = state.has_any(MagPacks, player)
        return gears and magic

    def guardArmorCheck(self, state, player):
        gears = state.has("Progressive Gear", player, 5)
        magic = state.has_any(MagPacks, player)
        return gears and magic

    def leechgraveCheck(self, state, player):
        gears = state.has("Progressive Gear", player, 5)
        magic = state.has_any(MagPacks, player)
        return gears and magic

    def crimsonPranksterCheck(self, state, player):
        gears = state.has("Progressive Gear", player, 5)
        magic = state.has_any(MagPacks, player)
        return gears and magic

    def rulerOfTheSkyCheck(self, state, player):
        gears = state.has("Progressive Gear", player, 5)
        magic = state.has_any(MagPacks, player)
        return gears and magic

    def xionCheck(self, state, player):
        gears = state.has("Progressive Gear", player, 5)
        magic = state.has_any(MagPacks, player)
        return gears and magic

    def saixCheck(self, state, player):
        gears = state.has("Progressive Gear", player, 5)
        magic = state.has_any(MagPacks, player)
        return gears and magic

    def rikuCheck(self, state, player):
        gears = state.has("Progressive Gear", player, 5)
        magic = state.has_any(MagPacks, player)
        return gears and magic

    def bossRuleCheck(self, world):
        location_rules = {
            LocationName.Mission32Clear: self.antlionCheck,
            LocationName.Mission32Clear2: self.antlionCheck,
            LocationName.Mission32Clear3: self.antlionCheck,
            "Completed Mission 32": self.antlionCheck,
            LocationName.Mission50Clear: self.infernalEngineCheck,
            LocationName.Mission50Clear2: self.infernalEngineCheck,
            LocationName.Mission50Clear3: self.infernalEngineCheck,
            "Completed Mission 50": self.infernalEngineCheck,
            LocationName.Mission61Clear: self.guardArmorCheck,
            LocationName.Mission61Clear2: self.guardArmorCheck,
            LocationName.Mission61Clear3: self.guardArmorCheck,
            "Completed Mission 61": self.guardArmorCheck,
            LocationName.Mission66Clear: self.leechgraveCheck,
            LocationName.Mission66Clear2: self.leechgraveCheck,
            LocationName.Mission66Clear3: self.leechgraveCheck,
            "Completed Mission 66": self.leechgraveCheck,
            LocationName.Mission69Clear: self.crimsonPranksterCheck,
            LocationName.Mission69Clear2: self.crimsonPranksterCheck,
            LocationName.Mission69Clear3: self.crimsonPranksterCheck,
            "Completed Mission 69": self.crimsonPranksterCheck,
            LocationName.Mission78Clear: self.rulerOfTheSkyCheck,
            LocationName.Mission78Clear2: self.rulerOfTheSkyCheck,
            LocationName.Mission78Clear3: self.rulerOfTheSkyCheck,
            "Completed Mission 78": self.rulerOfTheSkyCheck,
            LocationName.Mission90Clear: self.xionCheck,
            LocationName.Mission90Clear2: self.xionCheck,
            LocationName.Mission90Clear3: self.xionCheck,
            "Completed Mission 90": self.xionCheck,
            LocationName.Mission91Clear: self.saixCheck,
            LocationName.Mission91Clear2: self.saixCheck,
            LocationName.Mission91Clear3: self.saixCheck,
            "Completed Mission 91": self.saixCheck,
            "Defeat Riku": self.rikuCheck,
        }
        for location in world.multiworld.get_locations(world.player):
            if location.name in location_rules:
                rule = location_rules[location.name]
                set_rule(location, lambda state, rule=rule: rule(state, world.player))


class RulesChests:
    def argrabahRoofCheck(self, state,player):
        airslide = state.has("Progressive Air Slide",player)
        anyHiJump = state.has("Progressive High Jump",player)
        hijumpSlide = anyHiJump and airslide

        bigHiJump = state.has("Progressive High Jump",player,2)

        glide = state.has("Progressive Glide", player)

        return hijumpSlide or bigHiJump or glide


    def aliceHedgeCheck(self,state,player):
        return state.has("Progressive Glide", player) or state.has("Progressive High Jump", player, 2)



    def twilightRoofCheck(self,state,player):
        return state.has("Progressive Glide", player) or state.has("Progressive High Jump", player, 2)


    def caveHiChest(self,state,player):
        return state.has("Progressive High Jump",player,2)

    def secretDepthsChestCheck(self, state, player):
        return state.has("Progressive High Jump", player)

    def caveHiBackChest(self,state,player):
        hiJump = state.has("Progressive High Jump",player,2)
        glide = state.has("Progressive Glide", player)
        return hiJump and glide

    def chestRuleCheck(self, world):
        location_rules = {
            LocationName.Mission15Chest2: self.argrabahRoofCheck,
            LocationName.Mission16Chest2: self.argrabahRoofCheck,
            LocationName.Mission32Chest2: self.argrabahRoofCheck,
            LocationName.Mission19Chest0: self.argrabahRoofCheck,
            LocationName.Mission82Chest1: self.argrabahRoofCheck,
            LocationName.Mission34Chest0: self.argrabahRoofCheck,
            LocationName.Mission51Chest7: self.aliceHedgeCheck,
            LocationName.Mission55Chest4: self.aliceHedgeCheck,
            LocationName.Mission67Chest4: self.aliceHedgeCheck,
            LocationName.Mission59Chest2: self.twilightRoofCheck,
            LocationName.Mission48Chest7: self.caveHiChest,
            LocationName.Mission48Chest5: self.caveHiBackChest,
            LocationName.Mission68Chest3: self.caveHiBackChest,
            LocationName.Mission90Chest2: self.secretDepthsChestCheck,
        }
        for location in world.multiworld.get_locations(world.player):
            if location.name in location_rules:
                rule = location_rules[location.name]
                set_rule(location, lambda state, rule=rule: rule(state, world.player))

