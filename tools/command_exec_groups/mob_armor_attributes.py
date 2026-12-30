"""Mob attributes shared by /attribute, loaded data and gameplay (#31736)."""

GROUP = 'loaded mob armor attributes'


def cases(cmd, setup):
    cow = '00004141-0000-0000-0000-000000000001'
    walker = '00004141-0000-0000-0000-000000000002'
    changed_op = '00004141-0000-0000-0000-000000000003'
    bases = {'armor': 8, 'armor_toughness': 4, 'max_absorption': 6, 'friction_modifier': 1}

    def entry(name):
        return (f'{{id:"minecraft:{name}",base:{bases[name]}.0d,modifiers:['
                '{id:"test:wide",amount:0.5d,operation:"add_multiplied_base"}]}')

    attrs = ','.join(entry(name) for name in bases)
    ops = [cmd('/tick freeze', expect_result=1),
           cmd('/forceload add 14320 14320', expect_result=1),
           {'op': 'wait_chunks', 'chunks': [[895, 895]]},
           cmd('/summon cow 14323.5 200 14323.5 {UUID:[I;16705,0,0,1],NoAI:1b,NoGravity:1b,'
               'PersistenceRequired:1b,attributes:[' + attrs + ']}', expect_result=1),
           # A hit before any attribute query exercises both armor and toughness.
           cmd(f'/data get entity {cow} Health 1000', expect_result=10000),
           cmd(f'/damage {cow} 6 minecraft:mob_attack', expect_result=1),
           cmd(f'/data get entity {cow} Health 1000', expect_result=6468)]
    for name, base in bases.items():
        root = f'/attribute {cow} {name}'
        ops += [cmd(f'{root} base get 100', expect_result=base * 100),
                cmd(f'{root} get 100', expect_result=base * 150),
                cmd(f'{root} modifier add test:wide 1 add_value'),  # duplicate ID must fail
                cmd(f'{root} modifier value get test:wide 100', expect_result=50)]

    # Applying a new base to an existing instance keeps omitted modifiers.
    changed = ','.join(f'{{id:"minecraft:{name}",base:4.0d}}' for name in bases)
    ops += [cmd(f'/data merge entity {cow} {{attributes:[{changed}],AbsorptionAmount:18f}}', expect_result=1),
            cmd(f'/data get entity {cow} AbsorptionAmount', expect_result=18),
            cmd('/tick step 1', expect_result=1), {'op': 'tick', 'n': 1},
            cmd(f'/data get entity {cow} AbsorptionAmount', expect_result=6)]
    for name in bases:
        root = f'/attribute {cow} {name}'
        stored = f'/data get entity {cow} attributes[{{id:"minecraft:{name}"}}]'
        ops += [cmd(f'{root} base get 100', expect_result=400),
                cmd(f'{root} get 100', expect_result=600),
                cmd(stored, expect_result=3),
                cmd(f'{root} modifier remove test:wide', expect_result=1),
                cmd(f'{root} get 100', expect_result=400),
                cmd(stored, expect_result=2)]

    # AttributeInstance.apply keeps the old operation active even after
    # removing the newer modifier with that id. Only the base is saved.
    ops += [cmd('/summon cow 14326.5 200 14326.5 {UUID:[I;16705,0,0,3],NoAI:1b,NoGravity:1b,'
                'attributes:[' + entry('armor') + ']}', expect_result=1),
            cmd(f'/data merge entity {changed_op} ' + '{attributes:[{id:"minecraft:armor",base:5.0d,'
                'modifiers:[{id:"test:wide",amount:0.75d,operation:"add_value"}]}]}', expect_result=1),
            cmd(f'/attribute {changed_op} armor get 1000', expect_result=8625),
            cmd(f'/attribute {changed_op} armor modifier remove test:wide', expect_result=1),
            cmd(f'/attribute {changed_op} armor get 1000', expect_result=7500),
            cmd(f'/data get entity {changed_op} attributes[{{id:"minecraft:armor"}}]', expect_result=2),
            cmd(f'/damage {changed_op} 6 minecraft:mob_attack', expect_result=1),
            cmd(f'/data get entity {changed_op} Health 1000', expect_result=4960),
            cmd(f'/kill {changed_op}', expect_result=1)]

    # A grounded cow with no walking speed starts with a known horizontal
    # velocity. Both spellings of the attribute load into a single instance.
    ops += [cmd('/setblock 14330 199 14330 stone', expect_result=1),
            cmd('/summon cow 14330.5 200 14330.5 {UUID:[I;16705,0,0,2],OnGround:1b,'
                'Motion:[0.1d,-0.1d,0d],PersistenceRequired:1b,attributes:['
                '{id:"minecraft:movement_speed",base:0.0d},{id:"friction_modifier",base:2.0d,'
                'modifiers:[{id:"wide",amount:0.5d,operation:"add_multiplied_base"}]},'
                '{id:"minecraft:friction_modifier",base:1.0d}]}', expect_result=1),
            cmd(f'/data get entity {walker} attributes[{{id:"minecraft:friction_modifier"}}]', expect_result=3),
            cmd(f'/attribute {walker} friction_modifier modifier value get minecraft:wide 100', expect_result=50),
            cmd(f'/data get entity {walker} Motion[0] 1000000', expect_result=100000),
            cmd('/tick step 1', expect_result=1), {'op': 'tick', 'n': 1},
            cmd(f'/data get entity {walker} Motion[0] 1000000', expect_result=36400),
            cmd(f'/kill {cow}', expect_result=1), cmd(f'/kill {walker}', expect_result=1),
            *setup('/setblock 14330 199 14330 air', '/forceload remove 14320 14320', '/tick unfreeze')]
    return ops
