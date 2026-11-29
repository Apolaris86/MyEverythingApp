# Source for Teach topics: 365 days from Mon 30 Nov 2026. One row per week, Mon..Sun.
# Themes: Mon animals & nature, Tue my amazing body, Wed how things work, Thu sky, space & weather,
#         Fri world & people, Sat make & do, Sun feelings & big questions.
# Run: python3 topics_src.py  -> writes topics.json and topics.md next to this file.
import json, datetime, os

THEMES = ["Animals & nature", "My amazing body", "How things work", "Sky, space & weather",
          "World & people", "Make & do", "Feelings & big questions"]
START = datetime.date(2026, 11, 30)

WEEKS = [
 # w1 30 Nov (the 7 approved sample cards)
 ["Why do koalas sleep almost all day?", "Why do we have eyebrows?", "Why do magnets stick to the fridge but not the table?",
  "Why does the Moon change shape?", "Mikulás: why do Hungarian children put their boots in the window on 6 December?",
  "Make a rainbow with a glass of water", "What makes someone a good friend?"],
 # w2 7 Dec
 ["How do bees make honey?", "Why do we need to sleep?", "How does a straw work?", "Why is the sky blue?",
  "How do children in Japan go to school?", "Make a paper aeroplane: why does it fly?", "What can you do when you feel angry?"],
 # w3 14 Dec
 ["Why do cicadas sing so loudly in summer?", "Why do we need sunscreen?", "Why does ice melt?",
  "Why does the sun stay up so late in summer?", "Advent in Hungary: what is an adventi koszorú?",
  "Freeze a toy in ice and rescue it", "Why is it nice to say thank you?"],
 # w4 21 Dec (Christmas)
 ["Do reindeer really live where it snows?", "Why does my tummy rumble?", "How do fairy lights light up?",
  "Why is Christmas hot in Australia but snowy in Hungary?", "How do people celebrate Christmas around the world? (Jézuska in Hungary)",
  "Make a paper snowflake", "How does it feel to give a present?"],
 # w5 28 Dec (New Year)
 ["How do kangaroos carry their babies?", "Why do we need to drink water?", "How do fireworks make colours?",
  "Why does a new year start on 1 January?", "Why do Hungarians eat lentils on New Year's Day?",
  "Make a wish jar for the new year", "What would you like to get better at this year?"],
 # w6 4 Jan
 ["Why do sharks keep swimming?", "Why do we sweat when it's hot?", "Why do some things float and others sink?",
  "Where does rain come from?", "How do people live in the desert?", "Float-or-sink game in the bath or sink",
  "What does being brave mean?"],
 # w7 11 Jan
 ["How do baby turtles find the sea?", "Why do some people have freckles?", "How does a fan keep us cool?",
  "Why are there waves in the sea?", "Who lives in Antarctica?", "Make a foil boat: how many coins can it carry?",
  "What is patience?"],
 # w8 18 Jan
 ["Why are flamingos pink?", "How do our ears hear?", "How does a mirror work?", "What is a heatwave?",
  "What do children eat for breakfast around the world?", "Make a cup-and-string telephone",
  "How can you tell when someone is sad?"],
 # w9 25 Jan (Australia Day, back to school)
 ["How does a platypus find food with its eyes closed?", "Why do we lose our baby teeth?", "How does a zip work?",
  "Why is the sea salty?", "Who were the first people to live in Australia?", "Paint a rock with a happy face",
  "How do you feel about starting a new school year?"],
 # w10 1 Feb (Lunar New Year)
 ["Why do cats purr?", "Why do we yawn?", "How does a pencil write?", "What are shooting stars?",
  "Why do people celebrate Lunar New Year with red and dragons?", "Make a paper lantern",
  "How can we help a new kid feel welcome?"],
 # w11 8 Feb (Farsang)
 ["How do spiders make webs?", "Why do we have fingerprints?", "How does a bike move?",
  "Why do we see lightning before we hear thunder?", "What is Farsang, and why do people wear masks in Mohács?",
  "Make a paper mask for Farsang", "Is it okay to make mistakes?"],
 # w12 15 Feb
 ["Why do zebras have stripes?", "How does our nose smell things?", "Why are bubbles round?", "Why does the wind blow?",
  "How do people say hello around the world?", "Make giant bubbles", "What does it mean to share?"],
 # w13 22 Feb
 ["How does a caterpillar turn into a butterfly?", "Why do we blink?", "Why do wheels make things easier to move?",
  "What is a cloud made of?", "What languages do people speak in Australia?", "Make a pinwheel that spins in the wind",
  "How do you say sorry well?"],
 # w14 1 Mar (autumn)
 ["Why do some leaves change colour in autumn?", "Why do we shiver when we're cold?", "How does a torch work?",
  "Why do we have seasons?", "What games do children play in Kenya?", "Make leaf rubbings with crayons",
  "What does fair mean?"],
 # w15 8 Mar (15 March is Monday of next week)
 ["Where do birds go when they fly far away?", "How do our muscles move us?", "How does a clock tell the time?",
  "Why are some stars brighter than others?", "Why do Hungarians wear a red-white-green kokárda on 15 March?",
  "Make a kokárda (ribbon rosette)", "What makes you feel proud?"],
 # w16 15 Mar
 ["How do possums live in our gardens and roofs?", "Why do we get goosebumps?", "How does a seesaw work?",
  "How big is the Sun?", "Where is Hungary, and what is it like?", "Plant a bean in a jar and watch it grow",
  "Why do we keep promises?"],
 # w17 22 Mar (Easter Sunday 28 Mar)
 ["Why do chickens lay eggs?", "What does our heart do all day?", "How does a light switch work?",
  "Why do the planets go around the Sun?", "Easter in Hungary: why do boys sprinkle girls with water?",
  "Decorate eggs (tojásfestés)", "Why do people give each other gifts?"],
 # w18 29 Mar (daylight saving ends 4 Apr)
 ["Why do rabbits have such long ears?", "Why do we have bones?", "How do glasses help people see?",
  "Why do we change the clocks?", "What is the difference between a city and a village?", "Make a sundial with a stick",
  "What can you do when you feel left out?"],
 # w19 5 Apr
 ["How do ants work together?", "Why do we need to eat vegetables?", "How does a seatbelt keep us safe?",
  "What is gravity?", "Why do some people eat with chopsticks?", "Make a paper chain as long as the room",
  "How can you be a good listener?"],
 # w20 12 Apr
 ["Why do owls hunt at night?", "How do our eyes see colours?", "How does a lift go up and down?",
  "What is the Milky Way?", "What is it like to live on an island?", "Put on a shadow puppet show",
  "What does it feel like to be jealous?"],
 # w21 19 Apr (Earth Day 22 Apr, Anzac Day 25 Apr)
 ["Why do worms come out after rain?", "Why do we get hiccups?", "How does recycling work?",
  "Why should we look after planet Earth?", "How do people in the Arctic stay warm?", "Make a bird bath from a plant saucer",
  "Why do we remember people on Anzac Day?"],
 # w22 26 Apr (Hungarian Mother's Day: Sun 2 May)
 ["How do bats find their way in the dark?", "What happens when we breathe?", "How does a balloon rocket zoom?",
  "What is a comet?", "Anyák napja: how do Hungarians celebrate Mother's Day?", "Make a flower card for Anyák napja",
  "What makes our family special?"],
 # w23 3 May (Australian Mother's Day: Sun 9 May)
 ["Why do whales sing?", "Why do we brush our teeth?", "How does a camera take a photo?", "Why is Mars red?",
  "What is a school day like for children in Hungary?", "Make a flower press with heavy books",
  "How can we show Mum we love her?"],
 # w24 10 May
 ["How do snails carry their homes?", "Why do cuts get a scab?", "Where does the water go when we flush?",
  "How do rockets get to space?", "What do people wear in different countries?", "Make a balloon rocket on a string",
  "What can you do when you feel bored?"],
 # w25 17 May
 ["Why do dogs wag their tails?", "What are germs, and why do we wash our hands?", "How does a phone call travel?",
  "Which is the hottest planet?", "Who lived in castles? (Hungary has many!)", "Build a castle from boxes or cups",
  "What does it mean to be honest?"],
 # w26 24 May (Hungarian Children's Day: Sun 30 May)
 ["How do lyrebirds copy sounds?", "Why do we have belly buttons?", "How does a microwave heat food?",
  "Why do stars twinkle?", "Gyereknap: Children's Day in Hungary", "Make a crown from leaves and flowers",
  "What makes you feel happy?"],
 # w27 31 May (winter)
 ["Why do frogs croak?", "How do we taste our food?", "How do bridges stay up?", "What is frost?",
  "Why do some countries drive on the other side of the road?", "Build a paper bridge: how much can it hold?",
  "What can you do when you feel worried?"],
 # w28 7 Jun
 ["How do penguins keep warm?", "Why do we catch colds in winter?", "How does a heater warm a room?",
  "Does it ever snow in Australia?", "What do children in Hungary do in winter?", "Make a snow globe in a jar",
  "How do we look after someone who is sick?"],
 # w29 14 Jun
 ["How do echidnas protect themselves?", "Why do we have hair?", "How does a thermometer work?", "What is fog?",
  "How do people live in very cold places like Lapland?", "Build a blanket fort", "What helps you calm down?"],
 # w30 21 Jun (winter solstice 21 Jun)
 ["Why do some animals sleep all winter?", "Why do we cough and sneeze?", "How does an umbrella keep us dry?",
  "Why are winter days so short?", "What is it like to live in Budapest?", "Make a rain gauge from a bottle",
  "What makes a good team?"],
 # w31 28 Jun
 ["How do octopuses hide?", "How does our brain remember things?", "How does a toaster make toast?",
  "How did sailors use the stars to find their way?", "Why do people have different skin colours?",
  "Make a memory game with pairs of cards", "What makes everyone different and special?"],
 # w32 5 Jul (NAIDOC Week)
 ["Why is wombat poo shaped like cubes?", "Why do we need to exercise?", "Why do we slide down a slide?",
  "What is the Southern Cross?", "How do Aboriginal and Torres Strait Islander people share stories through art?",
  "Make a dot painting with cotton buds", "Why do we respect other people's cultures?"],
 # w33 12 Jul
 ["How can eagles see so far?", "Why do our fingers go wrinkly in the bath?", "How do electric cars work?",
  "What is a black hole?", "How do children get to school around the world?", "Make a paper helicopter spinner",
  "How can you help at home?"],
 # w34 19 Jul (Moon landing 20 Jul)
 ["Why do fish have scales?", "How does a broken bone fix itself?", "How do astronauts eat and sleep in space?",
  "How did people land on the Moon?", "What games do children play in Hungary?", "Make Moon craters with flour and marbles",
  "What is a dream?"],
 # w35 26 Jul
 ["How do jellyfish swim without a brain?", "Why do we need vitamins?", "How does a key open a lock?",
  "Why does Saturn have rings?", "What is a name day (névnap)?", "Make a birthday crown", "How can we make someone feel special?"],
 # w36 2 Aug
 ["Why do birds sing in the morning?", "Why do we have two eyes?", "How do computers follow instructions?",
  "Why is the Earth round?", "How do people build houses in different countries?", "Build a tower from paper cups",
  "What does it mean to be responsible?"],
 # w37 9 Aug
 ["How does a seed become a plant?", "How does our tongue help us talk?", "How does a vacuum cleaner suck up dust?",
  "How far away is the Moon?", "What are the Olympic Games?", "Hold a mini Olympics with paper medals",
  "How do you feel when you win or lose?"],
 # w38 16 Aug (Szent István 20 Aug, Book Week)
 ["How do crabs grow when their shell is hard?", "Why do we get dizzy when we spin?", "How does a guitar make music?",
  "What is a solar eclipse?", "Why are there fireworks in Budapest on 20 August?", "Make your own mini book",
  "What is your favourite story, and why?"],
 # w39 23 Aug
 ["How do tadpoles turn into frogs?", "Why do we get tired after running?", "How does a plane stay in the air?",
  "What are the planets in our solar system?", "Why do people write with different alphabets?", "Make a secret code",
  "What does it mean to be curious?"],
 # w40 30 Aug (Wattle Day 1 Sep, Father's Day Sun 5 Sep, spring)
 ["Why is golden wattle Australia's flower?", "How tall will I grow?", "How does water get to our taps?",
  "Why does spring come?", "What do the colours on flags mean?", "Colour-changing celery experiment",
  "What do you love doing with Dad?"],
 # w41 6 Sep
 ["Why do flowers smell nice?", "What are allergies?", "How do bike brakes stop us?", "Why do we have day and night?",
  "What is life like on a farm in Hungary?", "Make a flower from tissue paper", "What helps when you feel shy?"],
 # w42 13 Sep (magpie season)
 ["Why do magpies swoop in spring?", "How does our skin protect us?", "How do submarines go up and down?",
  "How hot is the Sun?", "How do people grow rice?", "Make a wind chime", "How can we be kind to animals?"],
 # w43 20 Sep
 ["How do baby animals learn?", "Why do we get bruises?", "How do traffic lights know when to change?",
  "What are tides?", "Who were the first explorers to sail around the world?", "Make a compass with a needle and water",
  "What does respect mean?"],
 # w44 27 Sep (daylight saving starts 3 Oct)
 ["Why do lizards lie in the sun?", "Why do our voices sound different?", "How do wind turbines make electricity?",
  "How do we know the Earth spins?", "What is life like in a rainforest village?", "Make a simple kite",
  "What does excited feel like?"],
 # w45 4 Oct
 ["Why do birds build nests?", "Why does our heart beat faster when we run?", "How is paper made?",
  "What are the southern lights?", "What is school like for children in China?", "Make a nest from twigs and grass",
  "How can we be good friends to nature?"],
 # w46 11 Oct
 ["Why do mosquitoes bite?", "What are growing pains?", "How does a battery work?", "What is a satellite?",
  "What is a táncház (Hungarian folk dance house)?", "Make a shaker instrument", "How does music make us feel?"],
 # w47 18 Oct
 ["How do dolphins talk to each other?", "Why do we need milk and calcium?", "How do pilots find their way?",
  "What does an astronaut do all day?", "Why do some people speak two languages, like us?",
  "Make an English-Hungarian word wall", "What do you like about yourself?"],
 # w48 25 Oct (Diwali 29 Oct, Halloween Sun 31 Oct)
 ["Why do pumpkins grow so big?", "What happens in our body when we're scared?", "How do glow sticks glow?",
  "Why is the night dark?", "Why do people light lamps for Diwali?", "Make a friendly monster puppet",
  "Is it okay to feel scared?"],
 # w49 1 Nov (jacaranda season)
 ["Why do jacaranda trees turn purple?", "Why do we have toenails?", "How do hot air balloons fly?",
  "What is space made of?", "What are Hungarian folk patterns (like Matyó embroidery)?", "Draw your own folk pattern",
  "What are you thankful for?"],
 # w50 8 Nov (Remembrance Day 11 Nov)
 ["Why do kookaburras laugh?", "Why do we wear a helmet when we ride?", "How do messages travel on the internet?",
  "Will people live on Mars one day?", "Why do we wear a red poppy on Remembrance Day?", "Make a paper poppy",
  "How can we help people who need it?"],
 # w51 15 Nov
 ["Why do beetles have hard shells?", "How does our body keep cool in summer?", "How does an escalator work?",
  "Why does the sky turn orange at sunset?", "Which are the biggest and smallest countries?", "Draw a map of your street",
  "What is the best thing you learned this year?"],
 # w52 22 Nov
 ["How do geckos walk on walls?", "Why do we laugh?", "How does a garden sprinkler work?",
  "How do we know what the weather will be tomorrow?", "How do people get ready for Christmas around the world?",
  "Make an Advent calendar", "What are you looking forward to this summer?"],
 # w53 29 Nov (one day)
 ["Which animal is the fastest in the world?"],
]

# Chinese corner: one extra card per week (Mum is Chinese, Dad Hungarian, the family lives in Australia).
# Festivals sit on (or near) their 2026-27 date; other weeks use the Friday. Each card also teaches a Mandarin word.
CHINESE = [
 ("Mum's language: how do you say hello in Chinese?", None),
 ("Why is red a lucky colour in China?", None),
 ("How do people write Chinese characters?", None),
 ("Dongzhi: why do Chinese families eat sweet rice balls (tangyuan) in December?", "2026-12-22"),
 ("What is the Chinese zodiac?", None),
 ("Where do giant pandas live?", None),
 ("Laba Festival: why do people eat a special porridge in January?", "2027-01-15"),
 ("How do families get their home ready for Chinese New Year?", None),
 ("What are red envelopes (hongbao)?", None),
 ("Chinese New Year: the Year of the Goat begins!", "2027-02-06"),
 ("The legend of Nian: why do people use red decorations and loud noises at New Year?", None),
 ("Lantern Festival: lanterns, riddles and sweet rice balls", "2027-02-20"),
 ("What is the difference between a lion dance and a dragon dance?", None),
 ("What is the Great Wall of China?", None),
 ("Who were the Terracotta Warriors?", None),
 ("How did people in China invent paper?", None),
 ("How do you count to ten in Chinese?", None),
 ("Why do people in China drink so much tea?", None),
 ("Qingming: how do Chinese families remember their great-grandparents?", "2027-04-05"),
 ("What is a tangram puzzle?", None),
 ("How did the first compass come from China?", None),
 ("What is silk, and how do silkworms make it?", None),
 ("What is Chinese paper-cutting?", None),
 ("What are kung fu and tai chi?", None),
 ("What are China's two great rivers, the Yellow River and the Yangtze?", None),
 ("Why do people eat long noodles on their birthday in China?", None),
 ("What is the Forbidden City?", None),
 ("Dragon Boat Festival: boat races and zongzi rice parcels", "2027-06-09"),
 ("Why is the number 8 lucky in China?", None),
 ("How are Chinese dragons different from dragons in European stories?", None),
 ("How did people in China print books long ago?", None),
 ("What was the Silk Road?", None),
 ("Why does Chinese have tones (the same sound, different meanings)?", None),
 ("What is Chinese chess (xiangqi)?", None),
 ("How are dumplings made, and why do families make them together?", None),
 ("Qixi: the story of the Cowherd and the Weaver Girl", "2027-08-08"),
 ("What is an abacus?", None),
 ("Why do Chinese opera performers paint their faces?", None),
 ("Who was Confucius, and what did he teach about kindness?", None),
 ("Why were kites first made in China?", None),
 ("How fast does bamboo grow?", None),
 ("Mid-Autumn Festival: mooncakes and the story of Chang'e on the Moon", "2027-09-15"),
 ("Why is fine porcelain called 'china'?", None),
 ("Why does the family name come first in Chinese names?", None),
 ("Double Ninth Festival: climbing hills and honouring grandparents", "2027-10-08"),
 ("What is Chinese calligraphy?", None),
 ("Why do some families have three cultures, like ours?", None),
 ("Who is the Monkey King?", None),
 ("What is a Chinatown?", None),
 ("What is jade, and why is it special in China?", None),
 ("Which animal year were you born in?", None),
 ("How do you say thank you and I love you in Chinese?", None),
]
assert len(CHINESE) == 52

days = []
for wi, week in enumerate(WEEKS):
    for di, topic in enumerate(week):
        n = wi * 7 + di
        d = START + datetime.timedelta(days=n)
        days.append({"day": n, "date": d.isoformat(), "weekday": d.strftime("%a"), "theme": THEMES[d.weekday()], "topic": topic})

assert len(days) == 365, len(days)
for x in days: x["id"] = f"d{x['day']:03d}"
extra = []
for wi, (topic, pinned) in enumerate(CHINESE):
    d = datetime.date.fromisoformat(pinned) if pinned else START + datetime.timedelta(days=wi * 7 + 4)  # Friday
    assert (d - START).days // 7 == wi, (topic, d)  # stays in its own week
    n = (d - START).days
    extra.append({"day": n, "date": d.isoformat(), "weekday": d.strftime("%a"), "theme": "Chinese corner", "topic": topic,
                  "id": f"d{n:03d}-cn", "bonus": True, "festival": bool(pinned)})
days = sorted(days + extra, key=lambda x: (x["day"], x.get("bonus", False)))
assert len(days) == 417
assert all(x["weekday"] == ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"][datetime.date.fromisoformat(x["date"]).weekday()] for x in days)
dupes = {t for t in [x["topic"] for x in days] if [x["topic"] for x in days].count(t) > 1}
assert not dupes, dupes

here = os.path.dirname(os.path.abspath(__file__))
json.dump(days, open(os.path.join(here, "topics.json"), "w"), indent=1, ensure_ascii=False)
lines = ["# Teach: 365 daily topics + 52 Chinese corner cards (Mon 30 Nov 2026 to Mon 29 Nov 2027)", "",
         "Mon animals & nature · Tue my amazing body · Wed how things work · Thu sky, space & weather · "
         "Fri world & people · Sat make & do · Sun feelings & big questions", ""]
month = None
for x in days:
    d = datetime.date.fromisoformat(x["date"])
    if d.strftime("%B %Y") != month:
        month = d.strftime("%B %Y"); lines += ["", "## " + month, "", "| Date | Theme | Topic |", "|---|---|---|"]
    lines.append(f"| {d.strftime('%a %d %b')} | {'🇨🇳 ' if x.get('bonus') else ''}{x['theme']} | {x['topic']}{' (festival day)' if x.get('festival') else ''} |")
open(os.path.join(here, "topics.md"), "w").write("\n".join(lines) + "\n")
print("ok", len(days), "cards (365 daily + 52 Chinese corner);", days[0]["date"], "to", days[-1]["date"])
