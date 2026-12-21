"""Sand Egyptian Future. All drawings use a 100 by 100 centerline grid."""
from dataclasses import dataclass

from egyptian.signs import dot, lens
from marain.build import circle


@dataclass(frozen=True)
class Sign:
    original: str
    future: str
    strokes: str
    weight: int = 27


SIGNS = {}


def add(code, original, future, path, weight=27):
    assert code not in SIGNS
    SIGNS[code] = Sign(original, future, path, weight)


def box(x, y, w, h, r=4):
    return (f'M{x+r} {y}h{w-2*r}q{r} 0 {r} {r}v{h-2*r}q0 {r} {-r} {r}'
            f'h{2*r-w}q{-r} 0 {-r} {-r}v{2*r-h}q0 {-r} {r} {-r}Z')


def steam(x, y, h=22):
    return f'M{x} {y}c8 -9 -8 -12 0 -{h}'


def rotors(x, y):
    return (f'M{x} {y}h18m-9 0v9l9 5h18l9 -5v-9m-9 0h18'
            f'M{x+17} {y+14}l3 8h14l3 -8M{x+27} {y+22}v5')


# The same gesture and tool fit each figure. Profiles, shoulders, backs
# and hips are independent curves. Nothing is encoded as clothing.
STAND, SIT, KNEEL, HEAD = '@stand', '@sit', '@kneel', '@head'
FORMS = ('nonbinary', 'masculine', 'feminine')
PROFILES = {
    'nonbinary': ('M68 36V30H62Q59 30 59 24L55 23 60 15C62 3 83 4 84 17Q85 24 78 30V36',
                  'M68 36Q58 40 62 52L62 61M78 36Q86 40 82 52L82 61'),
    'masculine': ('M67 36V31H59V24L55 22 60 16L63 8H77Q88 10 84 23L79 30V36',
                  'M67 36 57 40 62 53V61M79 36 89 41 82 54V61'),
    'feminine': ('M69 36V30Q60 29 60 23L57 21 62 14C67 4 82 7 82 18Q82 24 76 28V36',
                 'M69 36Q58 40 60 47Q66 55 60 61M76 36C91 42 73 51 84 61'),
}
LEGS = {
    STAND: 'M62 61 55 85 46 91H63L72 68 81 91H94L87 85 82 61',
    SIT: 'M62 61 49 57Q44 55 42 60L33 83 25 90H40L49 69 64 80H80M82 61Q98 90 80 90H51L64 80',
    KNEEL: 'M62 61 45 78Q38 90 51 90H92L85 81H62L82 61',
}


def draw(sign, form='nonbinary'):
    if not sign.strokes.startswith('@'):
        return sign.strokes
    head, body = PROFILES[form]
    pose, action = sign.strokes.split('M', 1)
    path = head + dot(66, 18)
    if pose != HEAD:
        legs = LEGS[pose]
        if form == 'feminine':
            legs = legs.replace('62 61', '60 61').replace('82 61', '84 61')
        path += body + legs
    return path + 'M' + action


def field(x, y, radius):
    return (f'M{x-radius} {y}q{radius} 8 {radius*2} 0'
            f'M{x-radius*.55} {y+9}q{radius*.55} 4 {radius*1.1} 0')


TOUCH = 'M73 44 57 54H39'
HOLD = 'M73 44 58 53 43 43H30'
DRONE = rotors(2, 7)
PAD = 'M25 46H47L52 57H30Z' + dot(37, 51)
BEAM = 'M20 39 12 53M40 39 48 53'
CUP = 'M7 51H47Q45 67 32 70H22Q10 67 7 51ZM19 76H36'

add(0x13043, 'Hoeing', 'Computer operator', STAND + TOUCH +
    box(6, 16, 39, 30, 5) + 'M14 25 20 31 14 37M27 37H35'
    'M6 54H39' + field(25, 66, 19))
add(0x13610, 'Plow team', 'Drone pilot', STAND + DRONE + PAD +
    'M71 44 55 57H51M17 33 10 41M44 33 50 40' + field(25, 70, 18))
add(0x13530, 'Reaping', 'Laser harvester', STAND + HOLD +
    'M8 91V67M16 91V62M24 91V68M6 78H27M14 55 24 42 18 39 12 46'
    'M24 42 33 31 42 35 36 43M6 54H24')
add(0x134F6, 'Gardener', 'Seedling scanner', SIT + HOLD +
    'M26 43V27Q12 27 10 13Q25 12 26 27Q27 12 43 13Q40 27 26 27M7 34V41H15M37 8H48V17')
add(0x134F8, 'Grain sheaf', 'Chip inspection', SIT + HOLD +
    box(14, 13, 26, 24) + box(22, 20, 10, 10, 1) +
    'M14 20H7M14 30H7M40 20H47M40 30H47M22 13V7M32 13V7')
add(0x134E5, 'Grain carrier', 'Cargo drone', SIT + DRONE + box(18, 37, 25, 13, 2) +
    'M31 32V37M70 45 58 53 43 45')
add(0x1352D, 'Grinding grain', 'Laptop operator', KNEEL + TOUCH +
    'M6 30H15L23 54H8ZM15 54H40L44 61H12Z' + field(22, 71, 15))
add(0x1352E, 'Grinding on one knee', 'Touch console', KNEEL + TOUCH +
    'M9 13H40L48 43H17ZM19 33 24 25 30 31 35 22M7 54H39' + field(23, 64, 16))
add(0x1352F, 'Measuring grain', 'Digital scales', STAND + HOLD +
    'M8 42H36M21 42V56M10 56H34L41 75H4ZM16 65H28M7 83Q22 92 37 83M13 31 21 21 29 31Z')
add(0x13540, 'Working at a block', 'Circuit assembly', KNEEL + TOUCH +
    'M7 69H41M15 69V57H29V69M30 55 19 38 27 30 41 47 38 54M19 37 9 21M9 16V9' + field(22, 77, 14))
add(0x13029, 'Brewer at a vat', 'Soup station', STAND + TOUCH + CUP +
    steam(16, 40) + steam(29, 40) + 'M11 83Q26 91 41 83')
add(0x1302A, 'Brewer in a vessel', 'Steam capsule', HEAD +
    'M68 36L58 48H32L23 40M78 36L88 48H94M13 49H93L81 81H25ZM32 90H74'
    'M32 60H74V71H32Z' + steam(19, 32) + steam(34, 32) + steam(49, 32))
add(0x1353F, 'Brewer in a jar', 'Fermentation pod', STAND + HOLD +
    box(9, 19, 33, 66, 15) + 'M16 24V11H34V24M9 50H42M9 70H42M10 89Q25 97 40 89'
    + circle(25, 35, 5) + dot(17, 60) + 'M25 60H34')
add(0x13001, 'Hand to mouth', 'Noodle break', SIT + HOLD +
    'M6 29H43Q39 43 25 43Q10 42 6 29ZM29 28 50 9M36 28 52 16' + steam(16, 21, 15))

# Herding and surveying. Each machine retains the movement of its older tool.
add(0x13038, 'Watching the herd', 'Radar watch', SIT + HOLD +
    'M6 25L36 7Q47 29 25 35Q12 37 6 25ZM20 16 15 8M26 35V43')
add(0x1354F, 'Seated shepherd', 'Remote sentry', SIT + DRONE +
    'M69 44 57 53 45 43H39M23 40Q31 34 39 40M28 47H34')
add(0x13550, 'Shepherd with staff', 'Signal mast', SIT + HOLD +
    'M25 43V25M12 19Q25 7 38 19M6 13Q25 -3 44 13' + circle(25, 26, 4))
add(0x13564, 'Herdsman with pack', 'Tracking beacon', STAND + HOLD +
    'M22 65V45M9 16Q22 26 35 16M5 7Q22 18 39 7' + lens(22, 33, 9) + field(22,73,15))
add(0x13565, 'Herdsman with pole', 'Survey rover', STAND + PAD +
    'M70 45 58 55H51M6 66H36L43 76V81H6ZM14 66V50H20M28 66V59'
    + circle(13, 86, 6) + circle(35, 86, 6))
add(0x13568, 'Herdsman with sack', 'Drone docking', STAND + DRONE + BEAM +
    'M5 62H48V70H5ZM70 43 56 53H48' + field(23, 78, 16))
add(0x13569, 'Herdsman with vessel', 'Power exchange', STAND + HOLD +
    box(9, 26, 30, 55, 6) + 'M18 26V18H30V26M27 36 17 54H30L20 70M7 88Q24 96 41 88')

# Seed measures become serving bowls. Their rims, vents and bases distinguish
# the variants even when only the lower half of the glyph is visible.
BOWL = 'M9 46H91Q83 79 50 79Q17 79 9 46ZM29 87H71'
STEAM = ''.join(steam(x, 35) for x in (31, 50, 69))
SPARK = 'M50 53 57 61 50 69 43 61Z'
RIM = 'M8 54H92L77 81H23ZM15 89H85'
POT = box(18, 48, 64, 35, 9) + 'M9 54H18M82 54H91M30 83V90M70 83V90'
add(0x1333D, 'Grain measure', 'Steaming bowl', BOWL + STEAM, 34)
add(0x1333E, 'Harvest measure', 'Noodle bowl', BOWL + 'M49 45 86 9M63 45 93 16' +
    steam(22, 37) + steam(38, 33) + SPARK, 30)
add(0x1333F, 'Hooked measure', 'Soup spoon', BOWL + 'M32 44 22 24Q17 13 9 18Q5 24 14 28L25 30'
    + steam(50, 36) + steam(68, 36) + 'M31 63H69')
add(0x13340, 'Handled measure', 'Heat sensor', BOWL + steam(31, 35) + steam(51, 35) +
    'M73 45V20' + circle(73, 14, 6) + 'M31 59H44' + dot(55, 59) + dot(66, 59))
add(0x14295, 'Measuring vessel', 'Meal cartridge', box(10, 33, 80, 42, 10) +
    'M10 46H90M25 60H41M64 59H77M70 53V65M31 23H69')
add(0x14296, 'Three grain streams', 'Steam vents', RIM + STEAM + 'M35 67H65', 34)
add(0x14297, 'Single grain stream', 'Hot broth', RIM + steam(50, 40, 30) + 'M44 67H56', 34)
add(0x14298, 'Measuring scoop', 'Heating pot', POT + steam(50, 38) + 'M33 65H67', 32)
add(0x14299, 'Long grain scoop', 'Induction pot', POT + steam(37, 39) + steam(61, 39) +
    'M33 58V72M50 58V72M67 58V72')
add(0x1429A, 'Cup measure', 'Thermal ration', POT + STEAM + circle(50, 65, 9))
add(0x1429B, 'Angled scoop', 'Smart cooker', POT + 'M23 48Q26 33 50 33T77 48M50 33V24H69' +
    steam(34, 25, 17) + dot(31, 66) + 'M46 66H69')
add(0x131E8, 'Four fruits', 'Four dumplings', BOWL + ''.join(circle(x, 38, 8) for x in (23,41,59,77)) +
    steam(33, 22, 15) + steam(67, 22, 15))
add(0x13EB1, 'Three fruits', 'Three dumplings', BOWL + ''.join(circle(x, 36, 10) for x in (28,50,72))
    + steam(50, 19, 13))
add(0x13EB2, 'Produce basket', 'Stacked steamer', RIM + 'M12 43H88M17 32H83' +
    steam(38, 24, 16) + steam(62, 24, 16) + dot(50, 67))

# Mobile field machines. Two wheels and sloping chassis echo the plow beam.
TRACK = box(14, 61, 72, 24, 12) + circle(28, 73, 5) + circle(72, 73, 5) + 'M41 73H59'
CAB = 'M27 61V41L40 29H70L78 61M46 29V48H27'
AXLE = circle(30, 71, 14) + circle(72, 71, 14) + 'M44 71H58M9 58H92' + dot(30,71) + dot(72,71)
ARM = 'M63 57 52 38 32 25M23 26 12 43M12 43 7 50M12 43 20 47' + circle(27, 22, 6)
add(0x13341, 'Plow', 'Robot tiller', TRACK + CAB + 'M28 48 9 38V56M59 29V14H71' + dot(62,44))
add(0x13B2D, 'Ox team and plow', 'Twin rovers', AXLE + box(11,30,34,26) + box(57,30,34,26)
    + 'M18 41H36M64 41H82M34 30V17M68 30V17M45 48H57')
add(0x1429C, 'Straight plow', 'Survey crawler', TRACK + 'M31 61V42H69V61M50 42V29' + box(26,12,48,17) + dot(37,20) + 'M49 20H65')
add(0x1429D, 'Curved plow', 'Radar crawler', TRACK + 'M27 61H72L63 46H40ZM50 46V36'
    'M27 34 69 11Q81 33 56 37Q38 42 27 34ZM48 22 42 11')
add(0x1429F, 'Braced plow', 'Solar rover', AXLE + 'M50 58V42M18 42 30 14H89L77 42ZM24 28H83M50 14 38 42M70 14 58 42')
add(0x142A0, 'Plow with loop', 'Charging rover', AXLE + CAB.replace('61','58') + 'M57 58V42H68M58 29V16H74M74 10V22H83V10ZM83 16H93')
add(0x142A1, 'Open plow', 'Picking rover', AXLE + ARM + 'M56 44H82V58M68 44V29H80')
add(0x142A2, 'Hoe scattering grain', 'Seed drone', rotors(23, 11) +
    'M35 36H65L59 49H41ZM32 61 23 77M50 61V80M68 61 77 77' + dot(18,89) + dot(50,90) + dot(82,89))

# The joint in a hoe becomes a servo. Its base identifies the work surface.
BASE = 'M28 89H92L83 77H37Z'
BOOM = ('M57 77 73 54M73 37 42 15M27 18 12 39M23 46 36 30M43 29 61 46M64 53 45 77'
        + lens(71, 46, 10) + circle(35, 21, 9))
CLAW = 'M12 39 6 53 13 60M23 46 23 59 17 65'
PROBE = 'M12 39 23 46 9 68Z'
PLATFORM = 'M6 89H94M14 77H86'
add(0x13338, 'Angled hoe', 'Gripper arm', BASE + BOOM + CLAW)
add(0x13339, 'Hoe variant', 'Inspection arm', BASE + BOOM + lens(16, 49, 10))
add(0x1333A, 'Hoe variant', 'Cutting arm', BASE + BOOM + PROBE)
add(0x1333B, 'Horizontal hoe', 'Plotter', PLATFORM + 'M22 76V20H85V35H38V77M64 35V52H79V35M72 52V66' + dot(30,27))
add(0x1333C, 'Open hoe', 'Scan head', 'M15 85H86M30 84V17H80L70 33H43V85M66 33V43M55 53 49 68M76 53 82 68M66 53V68')
add(0x13345, 'Excavating a pool', 'Circuit etcher', BOOM + PROBE + 'M6 89H94V77H6Z')
add(0x13346, 'Digging a basin', 'Laser cutter', BOOM + 'M12 39 23 46 13 54ZM12 62V70M89 77 80 91H14L5 77Z')
add(0x14290, 'Hoe on land', 'Factory arm', BOOM + CLAW + 'M6 77H94V88H6Z')
add(0x14291, 'Pick on land', 'Soil probe', 'M5 86H95M23 86V37L43 17H76L90 31V52H69V35H51L40 46V86M80 52V74' + dot(33,40))
add(0x14292, 'Hoe on soil', 'Precision seeder', BOOM + 'M12 39 23 46V56H12ZM6 77H94' + dot(18,66)
    + dot(25,89) + dot(50,89) + dot(75,89))
add(0x14293, 'Hoe on a circle', 'Orbital arm', BOOM.replace('57 77', '57 70').replace('45 77','47 69') + CLAW + circle(51,80,12))
add(0x14294, 'Crossed hoe', 'Calibration arm', BOOM + BASE + 'M10 38 25 48M8 51 22 37M6 74H24M15 65V83')
add(0x142A9, 'Pick over pool', 'Assembly line', 'M7 80H93M16 91H83M69 80V38H28V52H13V23H80V80'
    'M21 52V60M12 79V68H30V79M40 79V68H58V79')
add(0x142AA, 'Pick over basin', 'Print bed', 'M5 75H95L84 88H16ZM18 75V14H82V75M18 29H82M41 29V41L50 50 59 41V29M35 64H65M43 57H57')

# Crop units keep their count and arrangement. Flax bundles become data cables.
add(0x13EA5, 'One grain', 'Memory cell', box(29, 29, 42, 42, 9) + lens(50, 50, 11), 36)
add(0x131E0, 'Grains in a row', 'Horizontal bus', ''.join(lens(x, 50, 11) for x in (18,50,82))
    + 'M29 50H39M61 50H71', 30)
add(0x131E1, 'Grains in a column', 'Vertical bus', ''.join(lens(50, y, 11) for y in (18,50,82))
    + 'M50 29V39M50 61V71', 30)
add(0x131E2, 'Grain triangle', 'Mesh network', lens(22,27,12) + lens(78,27,12) + lens(50,76,12)
    + 'M34 27H66M28 38 44 65M72 38 56 65', 32)
add(0x131E3, 'Ear of wheat', 'Circuit stalk', 'M50 91V23M50 51 29 30M50 51 71 30M50 73 19 54M50 73 81 54'
    + ''.join(circle(x,y,6) for x,y in [(50,17),(24,25),(76,25),(14,50),(86,50)]), 32)
add(0x13EA6, 'Sprouting ear', 'Antenna array', 'M50 91V51M35 71H65M25 82H75'
    'M34 47Q16 31 34 15M66 47Q84 31 66 15M22 58Q-5 31 22 5M78 58Q105 31 78 5'
    + lens(50,31,10) + 'M50 41V51')
add(0x131E4, 'Heap of corn', 'Memory stack', ''.join(box(10+i*10,65-i*22,80-i*20,15,3)
    + dot(22+i*10,72-i*22) for i in range(3)), 31)
add(0x13E7A, 'Three papyrus stems', 'Triple receiver', 'M12 81H88M28 91H72M23 70H77'
    'M25 70V40M50 70V26M75 70V40' + ''.join(lens(x,y,9) for x,y in [(25,31),(50,17),(75,31)]))
add(0x131ED, 'Fruit vine', 'Sensor trellis', 'M11 88V24H89V88M11 43H89M28 43V57M50 43V73M72 43V57'
    + circle(28,64,7) + circle(50,80,7) + circle(72,64,7))
add(0x132FF, 'Shepherd’s crook', 'Radio wand', 'M45 91V54H55V91ZM50 54V41M24 38Q19 12 50 10Q81 12 76 38'
    'M34 35Q32 22 50 21Q68 22 66 35' + circle(50,35,6))

for code, label, count, side, depth in [
    (0x131E5, 'Power plug', 4, 1, 50), (0x131E6, 'Data plug', 5, 1, 42),
    (0x131E7, 'Audio plug', 5, 1, 62), (0x13EA8, 'Right coupler', 3, 1, 40),
    (0x13EA9, 'Left coupler', 3, -1, 40), (0x13EAA, 'Ribbon cable', 6, 1, 49),
    (0x13EAB, 'Signal cable', 2, 1, 55), (0x13EAC, 'Wide connector', 6, -1, 57),
    (0x13EAD, 'Fiber array', 4, 0, 38), (0x13EAF, 'Left adapter', 2, -1, 46),
    (0x13EB0, 'Right adapter', 3, 1, 58),
]:
    depth = min(depth, 53)
    pins = ''.join(f'M{50+9*(2*i-count+1)/2} {depth}V18' for i in range(count))
    cable = f'M43 {depth+16}V76H57V{depth+16}'
    if side:
        cable += f'M50 76v3q0 10 {side*11} 10h{side*24}'
    else:
        cable += 'M50 76V92'
    add(code, 'Flax bundle', label, box(18,depth,64,16) + pins + cable + dot(26,depth+8))
add(0x13EAE, 'Tied bundle', 'Cable harness', box(40,25,20,50) +
    ''.join(f'M10 {y}H40M60 {y}H90' for y in (35,45,55,65)) + dot(50,50))

# Irrigation and storage keep a shared grid of traces, LEDs and drive bays.
add(0x13207, 'Irrigation channel', 'Data channel', 'M7 29H39L61 51H93M7 49H33L55 71H93'
    + circle(20,68,8) + circle(80,32,8), 34)
add(0x13208, 'Irrigated field', 'Circuit board', box(8,17,84,66,6) + box(37,37,26,26,3)
    + 'M37 45H25V29M37 56H18M45 63V73M55 37V26M63 45H81M63 56H75V71'
    + dot(25,69) + dot(75,30))
add(0x13416, 'Canal line', 'Power rail', 'M7 50H93M9 38V62M91 38V62M50 36V64'
    + dot(30,37) + dot(70,63), 36)
add(0x13F02, 'Single canal', 'Data link', box(8,30,25,40) + box(67,30,25,40)
    + 'M33 43H67M33 57H67M17 43V57M83 43V57', 34)
for code, title, count, rail in [(0x13290,'Five terminals',5,True), (0x13FFB,'Sensor fence',4,True),
                                (0x13FFC,'Relay fence',3,True), (0x13FFD,'Field sensors',3,False),
                                (0x13FFE,'Field array',4,False)]:
    xs = [50 + (i - (count - 1)/2)*18 for i in range(count)]
    pins = ''.join(f'M{x} 73V36' + circle(x,30,6) for x in xs)
    add(code, 'Field fence', title, 'M7 73H93' + pins + ('M10 54H90' if rail else ''))
add(0x1431F, 'Arable land', 'Ground relays', 'M7 77H93M20 77V55M50 77V55M80 77V55'
    + ''.join(lens(x,42,13) for x in (20,50,80)))
add(0x13297, 'Threshing floor', 'Disk platter', circle(50,50,39) + lens(50,50,10)
    + 'M23 49Q24 24 50 23M50 77Q76 76 77 50M59 43 76 26', 32)

def drive(y):
    return box(17,y,66,19,4) + dot(28,y+9.5) + f'M43 {y+9.5}H71'


def rack(count):
    return field(50,80,34) + ''.join(drive(56-23*i) for i in range(count))


add(0x1329A, 'Granary', 'Server rack', rack(3))
add(0x13EC3, 'Low granary', 'Local drive', rack(1) + 'M24 56 34 35H66L76 56M39 46H61')
add(0x13FFF, 'Raised grain heap', 'Backup drive', rack(2))
add(0x14000, 'Granary with door', 'Data vault', box(20,11,60,68,6) + 'M10 85Q50 95 90 85M29 23H71M29 68H71'
    + lens(50,45,13) + 'M63 45H71')
DOME = 'M12 86Q50 97 88 86M21 78V43C21 5 79 5 79 43V78ZM21 61H79'
add(0x14001, 'Latticed granary', 'Mesh storage', DOME + 'M32 40H68M50 16V61M31 61 69 30M31 30 69 61')
add(0x14002, 'Dotted granary', 'Storage cluster', DOME +
    ''.join(circle(x,y,4) for x,y in [(50,28),(38,40),(62,40),(50,52)]))
add(0x14003, 'Round granary', 'Cloud storage', DOME + 'M37 40 50 28 63 40M50 28V51')
for code, title, h in [(0x14004,'Paired drives',35),(0x14005,'Mirror servers',16)]:
    add(code, 'Twin granaries', title, 'M7 86Q50 97 93 86' + ''.join(
        box(x,h,32,78-h,8) + f'M{x} 62h32' + dot(x+16,70) + f'M{x+10} {h+13}h12' for x in (12,56)))

# Projected cutting edges and mills, suspended between paired field lines.
EDGE = 'M12 58Q52 62 75 23L86 28Q72 68 12 58ZM75 23 79 10 90 15 86 28'
FLAT = 'M8 55Q43 56 78 33L91 42Q65 69 8 55ZM78 33 86 22 94 28 91 42'
add(0x13333, 'Sickle', 'Plasma blade', EDGE + field(47,76,34), 30)
add(0x13334, 'Flat sickle', 'Light blade', FLAT + field(47,76,34), 30)
add(0x13335, 'Eye and sickle', 'Optical cutter', EDGE + 'M7 27Q30 4 53 27Q30 46 7 27Z' + lens(30,26,9) + field(44,74,30))
add(0x13336, 'Sickle and platform', 'Edge projector', EDGE + box(11,23,34,18) + dot(21,32) + 'M30 32H37' + field(44,74,30))
add(0x13337, 'Flat sickle and platform', 'Light projector', FLAT + box(9,18,45,19) +
    'M19 27H44' + field(44,74,30))
add(0x1428F, 'Walking sickle', 'Mobile slicer', FLAT + 'M36 60 27 81H17M52 59 67 81H79M15 91H88')
add(0x13355, 'Baker’s rake', 'Heat tongs', 'M21 12 73 72H86M78 12 27 72H14' + circle(50,45,9) +
    field(50,79,30))
add(0x13356, 'Mortar and pestle', 'Magnetic mill', BOWL + 'M50 39V26' + lens(50,17,10) + 'M29 25Q24 32 29 39M71 25Q76 32 71 39')
add(0x142DA, 'Angular mortar', 'Resonance mill', RIM + lens(50,25,12) + field(50,35,34))
add(0x142DB, 'Flat mortar', 'Sonic mill', POT + lens(50,21,10) + 'M18 26Q50 52 82 26')
add(0x142DC, 'Handled mortar', 'Orbital mill', BOWL + lens(50,23,13) +
    'M31 18C-8 33 28 45 77 24Q95 16 72 14')
add(0x13357, 'Handled pestle', 'Field probe', box(41,9,18,43,7) + 'M59 18H74M50 52V64' + field(50,72,30))
add(0x13358, 'Pestle', 'Ion wand', box(42,10,16,44,7) + 'M42 26H58M50 54V62' + field(50,72,26))
add(0x142DD, 'Marked pestle', 'Pulse wand', box(41,10,18,46,8) + 'M28 37H72M50 56V65' + field(50,74,33))
add(0x13429, 'Milling tool', 'Turbine', lens(50,36,10) + 'M45 27 39 12Q48 4 61 10L54 26'
    'M41 40 28 51Q20 49 20 33L40 32M58 42 72 54Q82 47 80 33L60 34M50 46V64' + field(50,75,33))
