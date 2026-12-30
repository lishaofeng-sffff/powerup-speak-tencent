"""Cambridge Power Up Level 2-3 curriculum passages and dynamic scene composer.

Each scene features authentic Level 2 (Pre-A1/A1) and Level 3 (A1 Movers / early A2)
vocabulary, British English spelling, grammar targets, and multi-sentence mini-stories.
Supports both curated stories and fresh combinatorial generation on every refresh.
"""

from __future__ import annotations

import hashlib
import random
from typing import Any

SCENES: list[dict[str, Any]] = [
    {
        "id": "travel",
        "label": "Travel",
        "subtitle": "Journeys, maps & holidays",
        "level": "Level 2–3",
        "unit_ref": "PU L2 U8 · L3 U9",
        "passages": [
            {
                "id": "travel-1",
                "level": "Level 3",
                "grammar": "Past Simple · Going to",
                "title": "Train to the Coast",
                "sentences": [
                    "Last Saturday, my family took an early train to a sunny seaside town.",
                    "We packed our suitcases carefully and checked the railway map before leaving.",
                    "When we arrived at the harbour, colourful boats were bobbing gently on the blue sea.",
                    "Next summer, we are going to stay in a little cottage near the beach."
                ],
                "keywords": {
                    "suitcases": "/ˈsuːt.keɪ.sɪz/ — bags for clothes on a trip",
                    "railway": "/ˈreɪl.weɪ/ — tracks where trains travel",
                    "harbour": "/ˈhɑː.bə/ — a safe place on the coast for boats"
                }
            },
            {
                "id": "travel-2",
                "level": "Level 2",
                "grammar": "Present Continuous · Directions",
                "title": "At the Airport Gate",
                "sentences": [
                    "Dad is holding our passports while we wait near the bright airport window.",
                    "A big silver aeroplane is rolling slowly across the runway outside.",
                    "Our flight goes straight to Edinburgh, where my cousin lives by a tall castle.",
                    "I feel so excited because this is my very first journey above the clouds!"
                ],
                "keywords": {
                    "passports": "/ˈpɑːs.pɔːts/ — booklets you need to travel abroad",
                    "aeroplane": "/ˈeə.rə.pleɪn/ — British spelling for airplane",
                    "journey": "/ˈdʒɜː.ni/ — travelling from one place to another"
                }
            },
            {
                "id": "travel-3",
                "level": "Level 3",
                "grammar": "Past Continuous + When",
                "title": "Lost with a Compass",
                "sentences": [
                    "We were hiking up a quiet hill when thick white mist covered the path.",
                    "Luckily, my sister had a shiny compass and a folded map in her rucksack.",
                    "She turned left at the old wooden signpost and led us safely back to the village.",
                    "Everyone cheered loudly when we spotted the warm lights of our campsite."
                ],
                "keywords": {
                    "compass": "/ˈkʌm.pəs/ — a tool that always points north",
                    "rucksack": "/ˈrʌk.sæk/ — British word for backpack",
                    "signpost": "/ˈsaɪn.pəʊst/ — a sign showing directions"
                }
            },
            {
                "id": "travel-4",
                "level": "Level 2",
                "grammar": "Comparatives · Holiday Fun",
                "title": "Island Ferry Ride",
                "sentences": [
                    "The island ferry is much bigger and faster than the small rowing boats.",
                    "Cool wind blew across the top deck as seagulls flew high beside the flags.",
                    "We took lots of photos of the white lighthouse standing on the rocky cliff.",
                    "Travelling by sea is always more exciting than sitting in busy traffic!"
                ],
                "keywords": {
                    "ferry": "/ˈfer.i/ — a boat that carries people across water",
                    "lighthouse": "/ˈlaɪt.haʊs/ — a tall tower with a bright light for ships",
                    "cliff": "/klɪf/ — a high, steep wall of rock by the sea"
                }
            },
            {
                "id": "travel-5",
                "level": "Level 3",
                "grammar": "Could / Couldn't · Past Simple",
                "title": "Postcards from London",
                "sentences": [
                    "Yesterday morning, we rode on the top deck of a famous red double-decker bus.",
                    "From our seats, we could see the huge clock tower and the wide river below.",
                    "After lunch, we bought three cheerful postcards to send to our grandparents.",
                    "I couldn't stop smiling because every street looked like a storybook!"
                ],
                "keywords": {
                    "double-decker": "/ˌdʌb.əlˈdek.ə/ — a classic British bus with two levels",
                    "postcards": "/ˈpəʊst.kɑːdz/ — picture cards you mail from holiday",
                    "grandparents": "/ˈɡræn.peə.rənts/ — your mum or dad's parents"
                }
            },
            {
                "id": "travel-6",
                "level": "Level 2",
                "grammar": "Would like · Weather",
                "title": "Camping by the Lake",
                "sentences": [
                    "Tonight our family is pitching a bright orange tent beside a calm mountain lake.",
                    "The weather is sunny and mild, so we do not need our heavy raincoats.",
                    "Before sunset, I would like to walk along the wooden bridge and feed the ducks.",
                    "At night, we will wrap up in warm sleeping bags and count the stars."
                ],
                "keywords": {
                    "pitching": "/ˈpɪtʃ.ɪŋ/ — putting up a tent",
                    "raincoats": "/ˈreɪn.kəʊts/ — coats that keep you dry in rain",
                    "sunset": "/ˈsʌn.set/ — the time when the sun goes down"
                }
            }
        ],
        "templates": {
            "openers": [
                "On Sunday morning, we travelled by {transport} to {place}.",
                "Last holiday, my family planned a brilliant trip to {place}.",
                "Before sunrise, we packed our {item} and headed towards {place}."
            ],
            "middles": [
                "Along the way, we could see {sight} right outside the window.",
                "We checked our {tool} carefully and followed the path past {sight}.",
                "The weather was {weather}, so we stopped to take photos of {sight}."
            ],
            "closers": [
                "Next time, I would like to bring my best friend along too!",
                "It was the most unforgettable journey we have ever taken together.",
                "When we returned home, we stuck every ticket into our travel diary."
            ],
            "slots": {
                "transport": ["fast train", "red coach", "coastal ferry"],
                "place": ["a quiet seaside village", "a historic Scottish castle", "a green mountain valley"],
                "item": ["orange rucksacks", "blue suitcases", "cameras and jumpers"],
                "sight": ["sparkling waterfalls", "colourful fishing boats", "ancient stone bridges"],
                "tool": ["pocket compass", "folded railway map", "travel guidebook"],
                "weather": ["bright and breezy", "warm and sunny", "crisp and clear"]
            }
        }
    },
    {
        "id": "family",
        "label": "Family",
        "subtitle": "Home, routines & weekend joy",
        "level": "Level 2–3",
        "unit_ref": "PU L2 U1 · L2 U4",
        "passages": [
            {
                "id": "family-1",
                "level": "Level 2",
                "grammar": "Frequency Adverbs · Routines",
                "title": "Sunday Morning Pancakes",
                "sentences": [
                    "Every Sunday morning, my dad always makes golden pancakes in our sunny kitchen.",
                    "My little brother sets the table carefully with clean plates and warm milk.",
                    "Mum usually slices fresh strawberries while Grandpa tells funny stories from his childhood.",
                    "Eating breakfast together is my favourite part of the whole weekend!"
                ],
                "keywords": {
                    "pancakes": "/ˈpæn.keɪks/ — thin flat cakes cooked in a pan",
                    "usually": "/ˈjuː.ʒu.ə.li/ — most of the time",
                    "favourite": "/ˈfeɪ.vər.ɪt/ — British spelling for favorite"
                }
            },
            {
                "id": "family-2",
                "level": "Level 2",
                "grammar": "Comparatives · Homes",
                "title": "Our Bright Flat",
                "sentences": [
                    "Our new flat on the third floor is brighter and quieter than our old house.",
                    "It has a lovely balcony where Grandma grows sweet tomatoes and yellow sunflowers.",
                    "After school, my sister and I often water the plants and tidy our shared bedroom.",
                    "Even though the balcony is small, it feels like a peaceful secret garden."
                ],
                "keywords": {
                    "flat": "/flæt/ — British word for apartment",
                    "balcony": "/ˈbæl.kə.ni/ — an outdoor space attached to an upper floor",
                    "peaceful": "/ˈpiːs.fəl/ — calm and quiet"
                }
            },
            {
                "id": "family-3",
                "level": "Level 3",
                "grammar": "Have to · Helping at Home",
                "title": "Weekend Chores Team",
                "sentences": [
                    "On Saturday mornings, everyone in our family has to help with one job at home.",
                    "I sweep the wooden floor in the hallway while my twin sister folds the clean towels.",
                    "When we finish early, Dad plays a lively board game with us on the living room rug.",
                    "Working together as a team makes every chore much quicker and more fun!"
                ],
                "keywords": {
                    "hallway": "/ˈhɔːl.weɪ/ — the entrance passage inside a home",
                    "towels": "/ˈtaʊ.əlz/ — soft cloths for drying hands or body",
                    "chore": "/tʃɔː/ — a regular job you do at home"
                }
            },
            {
                "id": "family-4",
                "level": "Level 3",
                "grammar": "Past Simple · Relative Clauses",
                "title": "Grandma's Photo Album",
                "sentences": [
                    "Last evening, Grandma opened a heavy leather album that held old family photographs.",
                    "She showed me a picture of my dad when he was a cheeky boy with curly hair.",
                    "We laughed warmly at the tiny bicycle which he rode around the garden every afternoon.",
                    "Listening to family memories makes me feel proud of where I come from."
                ],
                "keywords": {
                    "album": "/ˈæl.bəm/ — a book for keeping photographs",
                    "cheeky": "/ˈtʃiː.ki/ — playfully mischievous (British English)",
                    "memories": "/ˈmem.ər.iz/ — moments you remember from the past"
                }
            },
            {
                "id": "family-5",
                "level": "Level 2",
                "grammar": "Present Continuous · Garden",
                "title": "Afternoon in the Garden",
                "sentences": [
                    "Today our whole family is spending a relaxing afternoon in the back garden.",
                    "Uncle Ben is fixing my wooden scooter while Aunt Clara is painting colourful plant pots.",
                    "Our playful puppy is chasing orange autumn leaves across the soft green grass.",
                    "Soon we will sit under the apple tree and share a jug of cool lemonade."
                ],
                "keywords": {
                    "garden": "/ˈɡɑː.dən/ — British word for yard",
                    "scooter": "/ˈskuː.tə/ — a two-wheeled ride you push with your foot",
                    "autumn": "/ˈɔː.təm/ — British word for fall"
                }
            },
            {
                "id": "family-6",
                "level": "Level 3",
                "grammar": "Going to · Celebrations",
                "title": "Mum's Birthday Surprise",
                "sentences": [
                    "Tomorrow is Mum's birthday, so we are going to plan a cheerful surprise party.",
                    "My brother drew a handmade card with bright orange balloons and a heartfelt message.",
                    "Tonight, Dad and I are baking a lemon sponge cake and hiding it in the cupboard.",
                    "I am sure Mum will love our thoughtful gifts when she wakes up!"
                ],
                "keywords": {
                    "cupboard": "/ˈkʌb.əd/ — a storage cabinet with doors and shelves",
                    "thoughtful": "/ˈθɔːt.fəl/ — kind and caring about others",
                    "cheerful": "/ˈtʃɪə.fəl/ — happy and bright"
                }
            }
        ],
        "templates": {
            "openers": [
                "Every {day}, my family loves spending quiet time together in our {room}.",
                "Last {day}, my parents and I enjoyed a cosy evening in the {room}.",
                "At the weekend, everyone in our flat gathers warmly in the {room}."
            ],
            "middles": [
                "Mum is {action1} while my younger brother is {action2}.",
                "Grandpa always tells wonderful stories as we finish {action1}.",
                "We help each other happily before {action2} together."
            ],
            "closers": [
                "Simple moments with family always make our home feel bright and safe.",
                "I feel so lucky to share so many laughs with the people I love.",
                "Before bedtime, we always say thank you for a lovely day."
            ],
            "slots": {
                "day": ["Friday evening", "Saturday afternoon", "Sunday morning"],
                "room": ["sunny kitchen", "warm living room", "flower-filled balcony"],
                "action1": ["baking sweet biscuits", "reading adventure books", "cooking vegetable soup"],
                "action2": ["building a wooden puzzle", "drawing colourful cards", "watering the green herbs"]
            }
        }
    },
    {
        "id": "school",
        "label": "School",
        "subtitle": "Subjects, clubs & classroom life",
        "level": "Level 2–3",
        "unit_ref": "PU L2 U1 · L3 U2",
        "passages": [
            {
                "id": "school-1",
                "level": "Level 2",
                "grammar": "School Rules · Must / Mustn't",
                "title": "Our Busy Library",
                "sentences": [
                    "Every Tuesday after lunch, our class walks quietly into the bright school library.",
                    "We must whisper softly so other pupils can read their storybooks without noise.",
                    "Today I borrowed a fascinating atlas filled with colourful maps of the world.",
                    "Reading for twenty minutes each day helps my English grow stronger and stronger!"
                ],
                "keywords": {
                    "pupils": "/ˈpjuː.pəlz/ — British word for school students",
                    "whisper": "/ˈwɪs.pə/ — to speak very softly",
                    "atlas": "/ˈæt.ləs/ — a book of maps"
                }
            },
            {
                "id": "school-2",
                "level": "Level 3",
                "grammar": "Timetable · Subjects",
                "title": "My Favourite Timetable",
                "sentences": [
                    "Wednesday is my favourite day at school because we have art and geography.",
                    "In the morning, our teacher taught us how rivers carve deep valleys through the hills.",
                    "After playtime, we mixed warm orange and golden yellow paint to draw a sunset.",
                    "Before the final bell rang, we pinned all our colourful paintings onto the classroom wall."
                ],
                "keywords": {
                    "timetable": "/ˈtaɪm.teɪ.bəl/ — British word for class schedule",
                    "geography": "/dʒiˈɒɡ.rə.fi/ — studying Earth, maps, and places",
                    "playtime": "/ˈpleɪ.taɪm/ — British word for school recess"
                }
            },
            {
                "id": "school-3",
                "level": "Level 3",
                "grammar": "Have to · Clubs",
                "title": "After-School Choir Club",
                "sentences": [
                    "On Thursdays, I stay after lessons to practise with our cheerful school choir.",
                    "We have to stand tall, take a deep breath, and watch our music teacher carefully.",
                    "This term we are learning a lively British folk song for the summer concert.",
                    "Singing in harmony with thirty classmates gives me goosebumps every single week!"
                ],
                "keywords": {
                    "practise": "/ˈpræk.tɪs/ — British verb spelling for practice",
                    "choir": "/kwaɪə/ — a group of people who sing together",
                    "term": "/tɜːm/ — British word for school semester"
                }
            },
            {
                "id": "school-4",
                "level": "Level 2",
                "grammar": "Present Simple · Classroom",
                "title": "Morning Assembly",
                "sentences": [
                    "Our school day always starts at half past eight with a friendly morning assembly.",
                    "The headteacher celebrates pupils who showed kindness or worked hard during the week.",
                    "Today our class presented a short poem about saving water and recycling paper.",
                    "Everyone clapped warmly as we walked proudly back to our desks."
                ],
                "keywords": {
                    "assembly": "/əˈsem.bli/ — a whole-school morning meeting",
                    "headteacher": "/ˌhedˈtiː.tʃə/ — British word for school principal",
                    "recycling": "/ˌriːˈsaɪ.klɪŋ/ — turning used materials into new things"
                }
            },
            {
                "id": "school-5",
                "level": "Level 3",
                "grammar": "Past Simple · History Project",
                "title": "History Museum Corner",
                "sentences": [
                    "Last week, our class built a mini museum in the corner of our classroom.",
                    "Each pair designed a neat poster about ancient Egypt or Roman villas in Britain.",
                    "I explained how children two thousand years ago wrote carefully on smooth wax tablets.",
                    "Our teacher said our project looked just like a real exhibition!"
                ],
                "keywords": {
                    "ancient": "/ˈeɪn.ʃənt/ — from a very long time ago",
                    "exhibition": "/ˌek.sɪˈbɪʃ.ən/ — a public display of interesting objects",
                    "poster": "/ˈpəʊ.stə/ — a large printed picture or notice"
                }
            },
            {
                "id": "school-6",
                "level": "Level 2",
                "grammar": "Superlatives · Sports Day",
                "title": "Sunny Sports Day",
                "sentences": [
                    "Sports Day is the most exciting outdoor event of the whole primary school year.",
                    "Our orange house team wore bright wristbands and cheered loudly from the grassy field.",
                    "I ran as fast as I could in the relay race and passed the baton smoothly.",
                    "Even though we came second, we were super proud of our brilliant teamwork!"
                ],
                "keywords": {
                    "primary": "/ˈpraɪ.mə.ri/ — school for children aged 5 to 11",
                    "relay": "/ˈriː.leɪ/ — a team race where runners pass a baton",
                    "baton": "/ˈbæt.ɒn/ — a short stick passed in a relay race"
                }
            }
        ],
        "templates": {
            "openers": [
                "In our {subject} lesson today, we worked together on a {project}.",
                "Every {day} morning, our class enjoys exploring new ideas in {subject}.",
                "Before playtime, our teacher asked us to design a {project} for {subject}."
            ],
            "middles": [
                "We used {supply} carefully and shared our best answers with our partner.",
                "Everyone listened attentively while two pupils presented their {project} at the whiteboard.",
                "We had to check every detail neatly before handing in our exercise books."
            ],
            "closers": [
                "Learning something new each day makes school feel like an adventure!",
                "Our teacher gave the whole group a bright gold star for great teamwork.",
                "I cannot wait to show my parents what we created in class today."
            ],
            "slots": {
                "subject": ["science", "geography", "art", "English", "history"],
                "project": ["colourful poster", "short story", "clever quiz", "mini model"],
                "day": ["Monday", "Wednesday", "Thursday"],
                "supply": ["coloured pencils and rulers", "scissors and recycled card", "notebooks and flashcards"]
            }
        }
    },
    {
        "id": "science",
        "label": "Science",
        "subtitle": "Experiments, space & materials",
        "level": "Level 2–3",
        "unit_ref": "PU L3 U5 · CLIL Science",
        "passages": [
            {
                "id": "science-1",
                "level": "Level 3",
                "grammar": "Made of · Materials",
                "title": "Sink or Float Lab",
                "sentences": [
                    "In our science lab today, we tested which everyday objects float or sink in water.",
                    "The light wooden spoon stayed on top, while the heavy metal key sank straight down.",
                    "We wrote down every prediction neatly in our notebooks before dropping each item.",
                    "Doing real experiments helps us understand how different materials behave!"
                ],
                "keywords": {
                    "float": "/fləʊt/ — to rest on top of water",
                    "prediction": "/prɪˈdɪk.ʃən/ — a smart guess about what will happen",
                    "materials": "/məˈtɪə.ri.əlz/ — what things are made from (wood, glass, metal)"
                }
            },
            {
                "id": "science-2",
                "level": "Level 3",
                "grammar": "Zero Conditional · Magnets",
                "title": "Magic of Magnets",
                "sentences": [
                    "When you hold a strong magnet close to paperclips, they jump across the desk like magic.",
                    "Magnets pull iron and steel, but they do not attract glass, rubber, or plastic.",
                    "Every magnet has a north pole and a south pole that push or pull each other.",
                    "Scientists use this invisible force to build compasses and super-fast trains!"
                ],
                "keywords": {
                    "magnet": "/ˈmæɡ.nət/ — an object that pulls certain metals",
                    "attract": "/əˈtrækt/ — to pull something closer",
                    "invisible": "/ɪnˈvɪz.ə.bəl/ — impossible to see with your eyes"
                }
            },
            {
                "id": "science-3",
                "level": "Level 3",
                "grammar": "Superlatives · Space",
                "title": "Looking Through a Telescope",
                "sentences": [
                    "Last Friday night, our science club set up a shiny telescope in the school playground.",
                    "The Moon looked huge and silver, covered with round craters and dark shadows.",
                    "Jupiter is the largest planet in our solar system, and Saturn wears bright icy rings.",
                    "Staring up at distant stars makes me dream of becoming an astronaut one day!"
                ],
                "keywords": {
                    "telescope": "/ˈtel.ɪ.skəʊp/ — a tube with lenses for seeing faraway stars",
                    "craters": "/ˈkreɪ.təz/ — large round holes on the surface of the Moon",
                    "astronaut": "/ˈæs.trə.nɔːt/ — a person trained to travel into space"
                }
            },
            {
                "id": "science-4",
                "level": "Level 2",
                "grammar": "Present Simple · Plant Growth",
                "title": "Growing Bean Seeds",
                "sentences": [
                    "Two weeks ago, I planted three tiny bean seeds inside a clear glass jar.",
                    "I placed the jar on a sunny windowsill and gave the soil a splash of water each morning.",
                    "Now strong green roots reach downwards while fresh leaves stretch towards the warm sunlight.",
                    "Every plant needs light, water, and clean air to grow tall and healthy."
                ],
                "keywords": {
                    "windowsill": "/ˈwɪn.dəʊ.sɪl/ — the shelf at the bottom of a window",
                    "roots": "/ruːts/ — the parts of a plant that grow underground",
                    "sunlight": "/ˈsʌn.laɪt/ — natural light from the sun"
                }
            },
            {
                "id": "science-5",
                "level": "Level 3",
                "grammar": "Cause & Effect · Water Cycle",
                "title": "Journey of a Raindrop",
                "sentences": [
                    "When the warm sun heats the ocean, tiny drops of water rise invisibly into the sky.",
                    "High above the mountains, the cool air turns them into fluffy grey and white clouds.",
                    "Soon the heavy droplets fall back to Earth as refreshing rain or soft winter snow.",
                    "The water flows through winding rivers and returns to the sea again and again!"
                ],
                "keywords": {
                    "droplets": "/ˈdrɒp.ləts/ — very tiny drops of liquid",
                    "fluffy": "/ˈflʌf.i/ — soft, light, and airy like cotton",
                    "winding": "/ˈwaɪn.dɪŋ/ — curving and turning along a path"
                }
            },
            {
                "id": "science-6",
                "level": "Level 3",
                "grammar": "Past Simple · Light & Shadows",
                "title": "Dancing Rainbow Prism",
                "sentences": [
                    "This morning, Miss Patel shone a bright white torch through a clear triangular glass prism.",
                    "Suddenly, a vivid rainbow of seven glowing colours appeared right across the classroom ceiling!",
                    "We discovered that ordinary white light is actually made of red, orange, yellow, green, and blue.",
                    "Science turns simple everyday moments into wonderful discoveries."
                ],
                "keywords": {
                    "torch": "/tɔːtʃ/ — British word for flashlight",
                    "prism": "/ˈprɪz.əm/ — a clear glass shape that splits light into colours",
                    "vivid": "/ˈvɪv.ɪd/ — very bright and clear"
                }
            }
        ],
        "templates": {
            "openers": [
                "Today in our science club, we explored how {topic} works in real life.",
                "With our safety goggles on, we set up a clever experiment about {topic}.",
                "Our teacher showed us a surprising demonstration all about {topic}."
            ],
            "middles": [
                "We observed {material} very carefully and recorded every change in our chart.",
                "When we tested {material}, the results surprised every single pupil in the room.",
                "First we made a smart prediction, and then we measured {material} step by step."
            ],
            "closers": [
                "Asking curious questions is the very best way to think like a young scientist!",
                "Now I understand how nature uses hidden rules everywhere around us.",
                "Next week we are going to share our discoveries at the school science fair."
            ],
            "slots": {
                "topic": ["sunlight and shadows", "sound vibrations", "magnets and metals", "floating and sinking"],
                "material": ["a clear glass beaker", "two smooth wooden blocks", "a small copper wire", "a warm bowl of water"]
            }
        }
    },
    {
        "id": "technology",
        "label": "Technology",
        "subtitle": "Robots, coding & smart gadgets",
        "level": "Level 2–3",
        "unit_ref": "PU L3 ICT · Future Tech",
        "passages": [
            {
                "id": "technology-1",
                "level": "Level 3",
                "grammar": "Will / Won't · Robotics",
                "title": "Our Classroom Robot",
                "sentences": [
                    "In coding club today, we programmed a little orange robot to drive through a maze.",
                    "First, we dragged colourful command blocks on our tablet screen to plan each turn.",
                    "When we pressed start, its tiny sensors spotted the wall and steered smoothly to the left!",
                    "In the future, helpful robots will tidy classrooms and carry heavy books for teachers."
                ],
                "keywords": {
                    "programmed": "/ˈprəʊ.ɡræmd/ — gave step-by-step instructions to a machine",
                    "sensors": "/ˈsen.səz/ — parts that detect light, sound, or objects",
                    "steered": "/stɪəd/ — guided the direction of a moving vehicle"
                }
            },
            {
                "id": "technology-2",
                "level": "Level 3",
                "grammar": "Must / Should · Digital Safety",
                "title": "Smart and Safe Online",
                "sentences": [
                    "Before I use my laptop for homework, I always check that the Wi-Fi is safe and steady.",
                    "You must keep your password secret and never share your home address with strangers online.",
                    "If a strange pop-up appears on the screen, you should ask a parent or teacher straight away.",
                    "Being a careful digital citizen keeps learning online fun, creative, and safe!"
                ],
                "keywords": {
                    "password": "/ˈpɑːs.wɜːd/ — a secret code that protects your account",
                    "strangers": "/ˈstreɪn.dʒəz/ — people you do not know",
                    "citizen": "/ˈsɪt.ɪ.zən/ — a responsible member of a community"
                }
            },
            {
                "id": "technology-3",
                "level": "Level 2",
                "grammar": "Can / Could · Creative Apps",
                "title": "Making a Mini Cartoon",
                "sentences": [
                    "Yesterday afternoon, I used a drawing app on my tablet to create a funny cartoon.",
                    "With a digital pen, I drew a cheerful fox flying a bright kite across a windy hill.",
                    "Then I recorded my own British voice so the character could introduce himself clearly.",
                    "Technology lets young creators turn wild ideas into moving stories in minutes!"
                ],
                "keywords": {
                    "tablet": "/ˈtæb.lət/ — a flat portable touchscreen computer",
                    "digital": "/ˈdɪdʒ.ɪ.təl/ — made or stored using computer technology",
                    "character": "/ˈkær.ək.tə/ — a person or animal in a story"
                }
            },
            {
                "id": "technology-4",
                "level": "Level 3",
                "grammar": "Future with Will · Green Tech",
                "title": "Solar-Powered Cars",
                "sentences": [
                    "At the science museum, we saw a sleek model car covered in dark shiny solar panels.",
                    "Instead of petrol, the battery charges directly from bright golden sunlight.",
                    "Electric buses and solar cars will keep our city air much cleaner and fresher.",
                    "When I grow up, I want to be an engineer who invents eco-friendly machines!"
                ],
                "keywords": {
                    "solar": "/ˈsəʊ.lə/ — powered by energy from the sun",
                    "petrol": "/ˈpet.rəl/ — British word for gasoline",
                    "engineer": "/ˌen.dʒɪˈnɪə/ — a person who designs and builds machines"
                }
            },
            {
                "id": "technology-5",
                "level": "Level 3",
                "grammar": "Present Simple · Everyday Tech",
                "title": "Video Call with Grandpa",
                "sentences": [
                    "Every Saturday evening, we tap the camera button to video call Grandpa in Bristol.",
                    "Even though he lives far away, his warm smile fills our bright screen in a single second.",
                    "I hold up my school paintings so he can admire every colour and ask clever questions.",
                    "Modern gadgets help families stay close no matter how many miles lie between them."
                ],
                "keywords": {
                    "gadgets": "/ˈɡædʒ.ɪts/ — small, clever electronic tools",
                    "admire": "/ədˈmaɪə/ — to look at something with joy and respect",
                    "screen": "/skriːn/ — the glowing surface of a phone or tablet"
                }
            },
            {
                "id": "technology-6",
                "level": "Level 3",
                "grammar": "Past Simple · 3D Printing",
                "title": "The 3D Printer Magic",
                "sentences": [
                    "Our ICT teacher showed us how a 3D printer builds real objects layer by tiny layer.",
                    "We designed a small star-shaped keyring on the computer using simple geometric shapes.",
                    "After thirty minutes of humming softly, a smooth orange keyring sat ready on the tray.",
                    "Watching an idea jump straight from a computer screen into my hand felt amazing!"
                ],
                "keywords": {
                    "keyring": "/ˈkiː.rɪŋ/ — a small ring that holds keys together",
                    "geometric": "/ˌdʒiː.əˈmet.rɪk/ — made of regular shapes like circles and stars",
                    "humming": "/ˈhʌm.ɪŋ/ — making a low, steady musical sound"
                }
            }
        ],
        "templates": {
            "openers": [
                "In our ICT workshop, we used a {device} to build a {creation}.",
                "This afternoon, my partner and I tried a new app on our {device}.",
                "Scientists and young inventors use a {device} to design a clever {creation}."
            ],
            "middles": [
                "First, we checked the {part} carefully so everything ran without a single glitch.",
                "By connecting a smart {part}, our {creation} could respond in less than a second.",
                "We tested every button patiently until the {part} worked smoothly."
            ],
            "closers": [
                "Smart technology will help make our future world cleaner and kinder.",
                "Always remember to rest your eyes and play outdoors after screen time!",
                "Coding feels just like solving a super fun puzzle with friends."
            ],
            "slots": {
                "device": ["slim tablet", "school laptop", "micro-computer"],
                "creation": ["mini weather station", "musical robot", "digital quiz game"],
                "part": ["light sensor", "solar battery", "touch screen", "tiny speaker"]
            }
        }
    },
    {
        "id": "friends",
        "label": "Friends",
        "subtitle": "Kindness, games & teamwork",
        "level": "Level 2–3",
        "unit_ref": "PU L2–3 SEL Missions",
        "passages": [
            {
                "id": "friends-1",
                "level": "Level 2",
                "grammar": "Adverbs of Manner · Kindness",
                "title": "A New Classmate",
                "sentences": [
                    "On Monday morning, a shy new boy named Noah joined our classroom.",
                    "He sat quietly at the back desk until I walked over and smiled warmly at him.",
                    "At break time, we shared our biscuits and played a lively game of table tennis.",
                    "By home time, Noah was laughing happily because he had already made three new friends!"
                ],
                "keywords": {
                    "classmate": "/ˈklɑːs.meɪt/ — someone in the same school class as you",
                    "biscuits": "/ˈbɪs.kɪts/ — British word for cookies",
                    "warmly": "/ˈwɔːm.li/ — in a kind and friendly way"
                }
            },
            {
                "id": "friends-2",
                "level": "Level 3",
                "grammar": "Past Continuous · Teamwork",
                "title": "Building a Treehouse Fort",
                "sentences": [
                    "Maya and I were building a cosy blanket fort when the afternoon rain started falling.",
                    "She held the wooden pegs firmly while I draped a bright orange sheet across two chairs.",
                    "Inside our secret hideout, we swapped comic books and invented silly riddles together.",
                    "Good friends can turn any rainy afternoon into the best adventure ever!"
                ],
                "keywords": {
                    "cosy": "/ˈkəʊ.zi/ — British spelling for cozy; warm and comfortable",
                    "hideout": "/ˈhaɪd.aʊt/ — a fun secret place to play",
                    "riddles": "/ˈrɪd.əlz/ — clever word puzzles to guess"
                }
            },
            {
                "id": "friends-3",
                "level": "Level 3",
                "grammar": "Relative Clauses · Character",
                "title": "My Best Mate Oliver",
                "sentences": [
                    "Oliver is a cheerful friend who always listens patiently when someone feels worried.",
                    "Every Friday after school, we cycle carefully along the park lane on our shiny bikes.",
                    "Last week, my bicycle chain slipped off, and Oliver stopped straight away to help me fix it.",
                    "A true friend is someone who stands beside you through sunny and cloudy days."
                ],
                "keywords": {
                    "mate": "/meɪt/ — friendly British word for friend",
                    "patiently": "/ˈpeɪ.ʃənt.li/ — calmly without rushing or getting cross",
                    "slipped": "/slɪpt/ — slid out of place by accident"
                }
            },
            {
                "id": "friends-4",
                "level": "Level 2",
                "grammar": "Let's · Sharing Hobbies",
                "title": "Roller Skating in the Park",
                "sentences": [
                    "This morning, my best friend Lily invited me to go roller skating in the sunny park.",
                    "At first I wobbled a little bit, so Lily held my hand and cheered me on brightly.",
                    "After ten minutes of careful practice, I glided smoothly all the way past the fountain!",
                    "Encouraging each other helps us try brave new skills without feeling scared."
                ],
                "keywords": {
                    "wobbled": "/ˈwɒb.əld/ — shook slightly while trying to balance",
                    "glided": "/ˈɡlaɪ.dɪd/ — moved smoothly and effortlessly",
                    "encouraging": "/ɪnˈkʌr.ɪ.dʒɪŋ/ — giving someone confidence and support"
                }
            },
            {
                "id": "friends-5",
                "level": "Level 3",
                "grammar": "Past Simple · Teamwork",
                "title": "The Science Poster Rescue",
                "sentences": [
                    "Just before class started, a sudden gust of wind blew my finished poster across the yard.",
                    "Three of my friends dashed quickly after the flying sheets and caught every single one.",
                    "Together we taped the torn corner neatly so it looked brand new again.",
                    "When friends look out for one another, small problems disappear in a flash!"
                ],
                "keywords": {
                    "gust": "/ɡʌst/ — a sudden strong puff of wind",
                    "dashed": "/dæʃt/ — ran very quickly",
                    "neat": "/niːt/ — tidy and well arranged"
                }
            },
            {
                "id": "friends-6",
                "level": "Level 2",
                "grammar": "Going to · Birthday Picnic",
                "title": "Friendship Bracelets",
                "sentences": [
                    "On Sunday, my friends and I are going to weave colourful friendship bracelets under the oak tree.",
                    "Each bracelet uses bright tangerine, cream, and sky-blue cotton threads.",
                    "We tie a knot for every happy memory we shared at school this year.",
                    "Whenever I glance at my wrist, I smile and think of my wonderful team!"
                ],
                "keywords": {
                    "weave": "/wiːv/ — to cross threads over and under to make a pattern",
                    "tangerine": "/ˌtæn.dʒəˈriːn/ — a bright, lively orange colour",
                    "glance": "/ɡlɑːns/ — to take a quick look"
                }
            }
        ],
        "templates": {
            "openers": [
                "At playtime today, my best friend {name} and I played {game} together.",
                "Every weekend, {name} comes over so we can enjoy {game} in the park.",
                "Last afternoon, {name} taught me how to play {game} with a big smile."
            ],
            "middles": [
                "Whenever someone made a mistake, we cheered warmly and said keep going!",
                "We took fair turns, shared our snacks, and laughed until our cheeks turned pink.",
                "Working together kindly made the tricky challenge feel easy and exciting."
            ],
            "closers": [
                "Kind words and fair play are the secret to a lasting friendship.",
                "Having a loyal friend makes every ordinary afternoon shine brightly!",
                "Tomorrow we are going to invite our whole group to join the fun."
            ],
            "slots": {
                "name": ["Charlie", "Sophie", "Leo", "Chloe", "Harry"],
                "game": ["badminton", "a treasure hunt", "table tennis", "a clever board game"]
            }
        }
    },
    {
        "id": "nature",
        "label": "Nature",
        "subtitle": "Forests, wildlife & weather",
        "level": "Level 2–3",
        "unit_ref": "PU L2 U2 · L2 U6 · L3 U4",
        "passages": [
            {
                "id": "nature-1",
                "level": "Level 2",
                "grammar": "There is/are · Countryside",
                "title": "Walk in the Woods",
                "sentences": [
                    "Early this morning, we walked along a narrow path through a peaceful green forest.",
                    "There were golden leaves crunching softly under our boots and tiny mushrooms beside the rocks.",
                    "High in a tall pine tree, a red squirrel was nibbling happily on a shiny acorn.",
                    "Listening to singing birds in the fresh air always makes my mind feel calm."
                ],
                "keywords": {
                    "squirrel": "/ˈskwɪr.əl/ — a small furry animal with a bushy tail",
                    "acorn": "/ˈeɪ.kɔːn/ — the smooth nut of an oak tree",
                    "crunching": "/ˈkrʌn.tʃɪŋ/ — making a crisp cracking sound"
                }
            },
            {
                "id": "nature-2",
                "level": "Level 2",
                "grammar": "Weather · Present Continuous",
                "title": "After the Summer Shower",
                "sentences": [
                    "Five minutes ago, dark grey clouds were pouring cool raindrops onto the grassy field.",
                    "Now the bright sun is peeking out again, and sparkling water drops cling to every leaf.",
                    "A wide rainbow arches gracefully over the quiet river and the distant green hills.",
                    "Even sudden summer showers bring fresh beauty to the countryside!"
                ],
                "keywords": {
                    "shower": "/ˈʃaʊ.ə/ — a short period of light or moderate rain",
                    "peeking": "/ˈpiː.kɪŋ/ — looking out slightly from behind something",
                    "arches": "/ˈɑː.tʃɪz/ — forms a smooth curved shape"
                }
            },
            {
                "id": "nature-3",
                "level": "Level 3",
                "grammar": "Superlatives · Wildlife",
                "title": "Butterfly Meadow",
                "sentences": [
                    "In July, the meadow behind Uncle Sam's farm bursts with wild purple and orange flowers.",
                    "Dozens of delicate butterflies flutter gently from petal to petal drinking sweet nectar.",
                    "Busy honeybees buzz softly as they carry yellow pollen back to their cosy wooden hive.",
                    "Protecting wild flowers helps keep our countryside full of life and colour!"
                ],
                "keywords": {
                    "meadow": "/ˈmed.əʊ/ — a grassy field filled with wild flowers",
                    "delicate": "/ˈdel.ɪ.kət/ — very light, soft, and easy to harm",
                    "nectar": "/ˈnek.tə/ — sweet liquid inside flowers"
                }
            },
            {
                "id": "nature-4",
                "level": "Level 3",
                "grammar": "Past Simple · Natural Wonders",
                "title": "The Thundering Waterfall",
                "sentences": [
                    "During our nature walk, we heard the rushing sound of a waterfall long before we saw it.",
                    "Silver water tumbled down a steep mossy rock wall into a crystal-clear mountain pool.",
                    "Cool mist tickled our noses as tiny silver fish darted playfully beneath the surface.",
                    "Nature creates the most wonderful sights when we take time to explore outdoors."
                ],
                "keywords": {
                    "waterfall": "/ˈwɔː.tə.fɔːl/ — water falling straight down over rocks",
                    "mossy": "/ˈmɒs.i/ — covered in soft green moss",
                    "darted": "/ˈdɑː.tɪd/ — moved very quickly and suddenly"
                }
            },
            {
                "id": "nature-5",
                "level": "Level 2",
                "grammar": "Present Simple · Seasons",
                "title": "Crisp Autumn Morning",
                "sentences": [
                    "When autumn arrives, the tall maple trees dress in brilliant shades of amber and copper.",
                    "The morning breeze feels crisp, so we wear cosy knitted jumpers and woollen scarves.",
                    "Wild geese fly together in a neat V-shape across the pale blue October sky.",
                    "Every single season brings its own special magic to the natural world!"
                ],
                "keywords": {
                    "amber": "/ˈæm.bə/ — a warm golden-orange colour",
                    "jumpers": "/ˈdʒʌm.pəz/ — British word for sweaters",
                    "breeze": "/briːz/ — a gentle, pleasant wind"
                }
            }
        ],
        "templates": {
            "openers": [
                "On a {weather} morning, we explored a quiet {habitat} near the hills.",
                "During our countryside walk, we paused beside a sparkling {habitat}.",
                "Nature feels alive whenever we visit the peaceful {habitat} at sunrise."
            ],
            "middles": [
                "We spotted a {animal} moving gracefully near the tall green grass.",
                "Gentle sunlight danced across the water while a {animal} searched for food.",
                "We stood completely still so we could watch a {animal} up close."
            ],
            "closers": [
                "Taking care of wildlife keeps our planet healthy and bright for everyone!",
                "We left only footprints behind and carried home wonderful memories.",
                "Spending time outdoors always fills me with energy and wonder."
            ],
            "slots": {
                "weather": ["breezy spring", "golden autumn", "sunny summer"],
                "habitat": ["mountain lake", "oak forest", "flower meadow", "winding river"],
                "animal": ["friendly hedgehog", "bright kingfisher", "curious red fox", "spotted deer"]
            }
        }
    },
    {
        "id": "food",
        "label": "Food",
        "subtitle": "Cooking, markets & picnics",
        "level": "Level 2–3",
        "unit_ref": "PU L2 U5 · L3 U3",
        "passages": [
            {
                "id": "food-1",
                "level": "Level 2",
                "grammar": "Some / Any · Cooking",
                "title": "Rainbow Fruit Salad",
                "sentences": [
                    "Today I helped Mum prepare a fresh rainbow fruit salad for our sunny garden picnic.",
                    "We washed some sweet strawberries, sliced two juicy oranges, and added shiny green grapes.",
                    "There wasn't any extra sugar inside because ripe fruit already tastes wonderfully sweet.",
                    "Sharing healthy snacks with friends makes every picnic feel like a celebration!"
                ],
                "keywords": {
                    "juicy": "/ˈdʒuː.si/ — full of fresh liquid flavour",
                    "ripe": "/raɪp/ — fully grown and ready to eat",
                    "picnic": "/ˈpɪk.nɪk/ — an outdoor meal eaten on a blanket"
                }
            },
            {
                "id": "food-2",
                "level": "Level 3",
                "grammar": "Would like · At the Café",
                "title": "At the Corner Bakery",
                "sentences": [
                    "Every Saturday morning, the warm smell of freshly baked bread drifts out of the corner bakery.",
                    "I politely asked the baker, I would like one crusty roll and two apricot tarts, please.",
                    "She placed them carefully in a crisp brown paper bag and wished us a lovely weekend.",
                    "Nothing tastes better than warm bread straight from the oven on a cool morning!"
                ],
                "keywords": {
                    "bakery": "/ˈbeɪ.kər.i/ — a shop that bakes and sells bread and cakes",
                    "politely": "/pəˈlaɪt.li/ — using kind, respectful manners",
                    "apricot": "/ˈeɪ.prɪ.kɒt/ — a soft, sweet golden-orange fruit"
                }
            },
            {
                "id": "food-3",
                "level": "Level 3",
                "grammar": "Sequencing · Making Soup",
                "title": "Golden Pumpkin Soup",
                "sentences": [
                    "First, we chopped orange pumpkin, sweet carrots, and a small onion on a wooden board.",
                    "Next, Dad gently cooked the vegetables in a big silver pot until they turned soft.",
                    "Then we blended everything into a velvety soup and sprinkled crunchy toasted seeds on top.",
                    "One warm spoonful immediately made the whole chilly evening feel cosy!"
                ],
                "keywords": {
                    "velvety": "/ˈvel.vɪ.ti/ — very smooth and creamy",
                    "sprinkled": "/ˈsprɪŋ.kəld/ — scattered small pieces lightly on top",
                    "chilly": "/ˈtʃɪl.i/ — a little bit cold"
                }
            },
            {
                "id": "food-4",
                "level": "Level 2",
                "grammar": "Countable / Uncountable · Market",
                "title": "The Farmers' Market",
                "sentences": [
                    "On Sunday morning, we carried our woven basket to the lively local farmers' market.",
                    "Bright stalls were stacked high with crisp red apples, golden honey, and fresh green peas.",
                    "A friendly farmer let us taste a tiny spoon of sweet orange marmalade on toast.",
                    "Buying fresh local food supports our neighbourhood and tastes extra delicious!"
                ],
                "keywords": {
                    "stalls": "/stɔːlz/ — small outdoor tables or booths at a market",
                    "marmalade": "/ˈmɑː.mə.leɪd/ — sweet British orange jam for toast",
                    "neighbourhood": "/ˈneɪ.bə.hʊd/ — British spelling for neighborhood"
                }
            },
            {
                "id": "food-5",
                "level": "Level 3",
                "grammar": "Past Simple · Baking",
                "title": "Oat and Honey Biscuits",
                "sentences": [
                    "Yesterday afternoon, my cousin and I put on our striped aprons to bake oat biscuits.",
                    "We measured crunchy oats, golden honey, and a pinch of cinnamon in a large mixing bowl.",
                    "After twelve minutes in the warm oven, the kitchen smelled sweet and toasted.",
                    "We packed half the biscuits in a neat tin to surprise our helpful neighbour!"
                ],
                "keywords": {
                    "aprons": "/ˈeɪ.prənz/ — cloth covers worn to keep clothes clean while cooking",
                    "cinnamon": "/ˈsɪn.ə.mən/ — a warm, sweet-smelling spice",
                    "tin": "/tɪn/ — a metal box with a lid for storing biscuits"
                }
            }
        ],
        "templates": {
            "openers": [
                "Today in our bright kitchen, we cooked {dish} from scratch.",
                "Before dinner, I put on my apron and helped prepare {dish}.",
                "For our weekend treat, Dad and I decided to make {dish}."
            ],
            "middles": [
                "We washed {ingredient} carefully and stirred everything with a wooden spoon.",
                "The kitchen soon filled with the warm, delicious scent of {ingredient}.",
                "Adding fresh {ingredient} gave the meal a colourful and healthy crunch."
            ],
            "closers": [
                "Cooking homemade food together is joyful, tasty, and good for our bodies!",
                "Everyone at the table smiled and asked politely for a second helping.",
                "We washed up the bowls together so the kitchen sparkled clean."
            ],
            "slots": {
                "dish": ["warm tomato pasta", "golden vegetable soup", "fresh berry yoghurt bowls", "crispy cheese toasties"],
                "ingredient": ["sweet basil leaves", "bright orange carrots", "ripe cherry tomatoes", "toasted pumpkin seeds"]
            }
        }
    },
    {
        "id": "health",
        "label": "Health",
        "subtitle": "Sports, sleep & healthy habits",
        "level": "Level 2–3",
        "unit_ref": "PU L2 U7 · L3 U3",
        "passages": [
            {
                "id": "health-1",
                "level": "Level 3",
                "grammar": "Should / Shouldn't · Habits",
                "title": "Healthy Energy Routine",
                "sentences": [
                    "To feel bright and strong every day, children should drink plenty of clean water.",
                    "We should stretch our arms and legs gently before running around the playground.",
                    "You shouldn't stay up too late looking at bright screens before bedtime.",
                    "A good night's sleep charges our brains just like sunshine charges a solar battery!"
                ],
                "keywords": {
                    "stretch": "/stretʃ/ — to lengthen your muscles gently",
                    "plenty": "/ˈplen.ti/ — more than enough",
                    "bedtime": "/ˈbed.taɪm/ — the regular time you go to sleep"
                }
            },
            {
                "id": "health-2",
                "level": "Level 2",
                "grammar": "Present Simple · Swimming",
                "title": "Saturday Swimming Lesson",
                "sentences": [
                    "Every Saturday morning, I grab my orange goggles and head to the local swimming pool.",
                    "Our friendly coach teaches us how to kick steadily and breathe smoothly to the side.",
                    "Today I swam two whole lengths without stopping once to hold the poolside!",
                    "Swimming makes my heart strong and leaves me feeling refreshed all afternoon."
                ],
                "keywords": {
                    "goggles": "/ˈɡɒɡ.əlz/ — special glasses that protect eyes underwater",
                    "coach": "/kəʊtʃ/ — a sports teacher or trainer",
                    "refreshed": "/rɪˈfreʃt/ — full of fresh energy again"
                }
            },
            {
                "id": "health-3",
                "level": "Level 3",
                "grammar": "Past Simple · Feeling Better",
                "title": "Visiting Doctor Chen",
                "sentences": [
                    "Last Monday I woke up with a tickly cough and a warm temperature, so I stayed at home.",
                    "Doctor Chen listened carefully to my breathing and checked my throat with a tiny torch.",
                    "She told me to rest quietly, sip warm lemon honey water, and eat light vegetable soup.",
                    "Two days later, my energy bounced right back and I returned happily to class!"
                ],
                "keywords": {
                    "temperature": "/ˈtem.prə.tʃə/ — how hot or cold your body is",
                    "cough": "/kɒf/ — pushing air noisily out of your throat",
                    "bounced": "/baʊnst/ — sprang back quickly"
                }
            },
            {
                "id": "health-4",
                "level": "Level 2",
                "grammar": "Must · Clean Teeth",
                "title": "Sparkling Smile",
                "sentences": [
                    "Every morning and night, we must brush our teeth carefully for two full minutes.",
                    "I play my favourite upbeat song while tiny minty bubbles clean every single tooth.",
                    "Crunchy carrots and crisp apples also help keep our gums healthy and strong.",
                    "Taking care of our smiles today keeps them bright for our whole lives!"
                ],
                "keywords": {
                    "upbeat": "/ˌʌpˈbiːt/ — happy, cheerful, and full of energy",
                    "minty": "/ˈmɪn.ti/ — tasting fresh like mint leaves",
                    "gums": "/ɡʌmz/ — the firm pink tissue around your teeth"
                }
            },
            {
                "id": "health-5",
                "level": "Level 3",
                "grammar": "Adverbs · Mindfulness",
                "title": "Calm Breathing Break",
                "sentences": [
                    "Whenever I feel nervous before a big test, I sit up straight and close my eyes gently.",
                    "I breathe in slowly through my nose for four counts and breathe out softly for four counts.",
                    "My racing heartbeat slows down, and my busy thoughts become clear and calm again.",
                    "Looking after our minds is just as important as exercising our bodies!"
                ],
                "keywords": {
                    "nervous": "/ˈnɜː.vəs/ — feeling slightly worried or uneasy",
                    "heartbeat": "/ˈhɑːt.biːt/ — the steady rhythm of your heart",
                    "exercising": "/ˈek.sə.saɪ.zɪŋ/ — moving your body to stay fit"
                }
            }
        ],
        "templates": {
            "openers": [
                "Staying active is easy when we practise {sport} twice a week.",
                "After school today, I put on my trainers and enjoyed {sport} outside.",
                "My coach says {sport} builds strong muscles and happy teamwork."
            ],
            "middles": [
                "First we warm up carefully for five minutes so our joints feel ready.",
                "Drinking cool water during breaks keeps our energy steady and bright.",
                "Remembering to breathe deeply helps us focus and move with balance."
            ],
            "closers": [
                "Healthy habits every day help us grow tall, cheerful, and confident!",
                "Afterwards, a colourful dinner and nine hours of sleep recharge us completely.",
                "Moving our bodies outdoors always puts a huge smile on our faces."
            ],
            "slots": {
                "sport": ["cycling", "football", "swimming", "skipping rope", "badminton"]
            }
        }
    },
    {
        "id": "city",
        "label": "City",
        "subtitle": "Museums, shops & directions",
        "level": "Level 2–3",
        "unit_ref": "PU L2 U8 · L3 U6–7",
        "passages": [
            {
                "id": "city-1",
                "level": "Level 2",
                "grammar": "Directions · Town Places",
                "title": "Finding the Bookshop",
                "sentences": [
                    "Excuse me, could you tell me the way to the children's bookshop in the town square?",
                    "Go straight past the sunny flower market, then turn right at the stone fountain.",
                    "You will spot the cosy bookshop with its bright orange awning opposite the library.",
                    "Inside, tall wooden shelves are packed with exciting stories waiting to be discovered!"
                ],
                "keywords": {
                    "square": "/skweə/ — an open public area in a town",
                    "awning": "/ˈɔː.nɪŋ/ — a cloth roof over a shop window",
                    "opposite": "/ˈɒp.ə.zɪt/ — facing directly across from something"
                }
            },
            {
                "id": "city-2",
                "level": "Level 3",
                "grammar": "Past Simple · Museums",
                "title": "Dinosaur Hall",
                "sentences": [
                    "Last Sunday, our family visited the grand natural history museum in the city centre.",
                    "As soon as we walked through the tall glass doors, we gasped at a giant dinosaur skeleton!",
                    "A helpful guide explained how scientists carefully uncovered the ancient bones in rocky cliffs.",
                    "Before leaving, we explored the gift shop and chose a bright glowing star chart."
                ],
                "keywords": {
                    "centre": "/ˈsen.tə/ — British spelling for center",
                    "skeleton": "/ˈskel.ɪ.tən/ — all the bones supporting a body",
                    "uncovered": "/ʌnˈkʌv.əd/ — found something hidden beneath earth or rock"
                }
            },
            {
                "id": "city-3",
                "level": "Level 3",
                "grammar": "Present Continuous · Street Festival",
                "title": "Lantern Street Festival",
                "sentences": [
                    "Tonight the main high street is glowing with hundreds of warm tangerine paper lanterns.",
                    "Street musicians are playing cheerful violins while families stroll happily along the pavement.",
                    "Colourful banners flutter above the cafés, and children hold spinning paper windmills.",
                    "Our city feels warm, welcoming, and full of joyful energy during the festival!"
                ],
                "keywords": {
                    "lanterns": "/ˈlæn.tənz/ — decorative lamps glowing softly at night",
                    "pavement": "/ˈpeɪv.mənt/ — British word for sidewalk",
                    "stroll": "/strəʊl/ — to walk slowly and happily"
                }
            },
            {
                "id": "city-4",
                "level": "Level 2",
                "grammar": "Comparatives · Transport",
                "title": "Underground Adventure",
                "sentences": [
                    "The underground train zooms smoothly beneath the busy streets faster than any taxi.",
                    "Every station has colourful wall tiles and clear glowing signs showing the next stop.",
                    "We stood safely behind the yellow line and offered our seats to an elderly lady.",
                    "Travelling politely around the city makes the journey pleasant for every passenger!"
                ],
                "keywords": {
                    "underground": "/ˌʌn.dəˈɡraʊnd/ — British word for subway train",
                    "elderly": "/ˈel.dəl.i/ — older, senior people",
                    "passenger": "/ˈpæs.ən.dʒə/ — someone travelling on a train, bus, or boat"
                }
            },
            {
                "id": "city-5",
                "level": "Level 3",
                "grammar": "Going to · City Park",
                "title": "Botanical Glasshouse",
                "sentences": [
                    "This afternoon we are going to walk across the footbridge to the city botanical garden.",
                    "Inside the curved glasshouse, towering palm trees and bright tropical orchids grow all year round.",
                    "Outside, cyclists glide along tidy orange bike lanes lined with leafy plane trees.",
                    "Green parks give busy cities fresh air and peaceful places to meet friends!"
                ],
                "keywords": {
                    "footbridge": "/ˈfʊt.brɪdʒ/ — a bridge built just for people walking",
                    "glasshouse": "/ˈɡlɑːs.haʊs/ — a large glass building for growing plants",
                    "cyclists": "/ˈsaɪ.klɪsts/ — people riding bicycles"
                }
            }
        ],
        "templates": {
            "openers": [
                "On Saturday afternoon, we walked down the lively high street to visit the {landmark}.",
                "Right across from the sunny town square stands our favourite {landmark}.",
                "Our class went on an exciting city trip to explore the {landmark}."
            ],
            "middles": [
                "To get there, we crossed the {crossing} and turned left at the bright clock tower.",
                "Friendly people waved from the corner cafés as buses rolled smoothly past the {crossing}.",
                "Inside, colourful displays and helpful signs showed us amazing stories from our city."
            ],
            "closers": [
                "Exploring our city on foot reveals hidden treasures around every corner!",
                "Afterwards, we stopped at a little bench to sketch our favourite building.",
                "I love how busy streets and quiet green parks fit together in town."
            ],
            "slots": {
                "landmark": ["art gallery", "science museum", "central library", "puppet theatre"],
                "crossing": ["zebra crossing", "stone footbridge", "flower market"]
            }
        }
    }
]

SCENE_MAP: dict[str, dict[str, Any]] = {s["id"]: s for s in SCENES}


def list_scenes_summary() -> list[dict[str, Any]]:
    return [
        {
            "id": s["id"],
            "label": s["label"],
            "subtitle": s["subtitle"],
            "level": s["level"],
            "unit_ref": s["unit_ref"],
            "passage_count": len(s["passages"]),
        }
        for s in SCENES
    ]


def compose_dynamic_passage(scene: dict[str, Any], seed: int | None = None) -> dict[str, Any]:
    """Compose a fresh Power Up L2-3 multi-sentence description from scene templates."""
    rng = random.Random(seed)
    tpl = scene["templates"]
    slots = {k: rng.choice(v) for k, v in tpl["slots"].items()}

    s1 = tpl["openers"][rng.randrange(len(tpl["openers"]))].format(**slots)
    s2 = tpl["middles"][rng.randrange(len(tpl["middles"]))].format(**slots)
    s3 = tpl["closers"][rng.randrange(len(tpl["closers"]))].format(**slots)
    sentences = [s1, s2, s3]

    digest = hashlib.sha1(" ".join(sentences).encode("utf-8")).hexdigest()[:8]
    return {
        "id": f"{scene['id']}-dyn-{digest}",
        "level": scene["level"],
        "grammar": "Power Up Mix · Fluency",
        "title": f"{scene['label']} Spotlight",
        "sentences": sentences,
        "keywords": {},
        "generated": True,
    }


def get_passage(
    scene_id: str,
    exclude_ids: list[str] | None = None,
    passage_id: str | None = None,
) -> dict[str, Any]:
    scene = SCENE_MAP.get(scene_id, SCENES[0])
    excluded = set(exclude_ids or [])

    if passage_id:
        for p in scene["passages"]:
            if p["id"] == passage_id:
                return _enrich_passage(scene, p)

    candidates = [p for p in scene["passages"] if p["id"] not in excluded]
    if candidates:
        try:
            from .tts_service import has_cached_eva_passage

            studio_candidates = [p for p in candidates if has_cached_eva_passage(p.get("sentences", []))]
            pool = studio_candidates if studio_candidates else candidates
        except Exception:
            pool = candidates
        chosen = random.choice(pool)
        return _enrich_passage(scene, chosen)

    # Once all curated stories in a scene have been seen, blend curated & fresh composed stories
    if random.random() < 0.65:
        chosen = compose_dynamic_passage(scene)
        return _enrich_passage(scene, chosen)

    pool = [p for p in scene["passages"] if p["id"] != (exclude_ids[-1] if exclude_ids else None)]
    chosen = random.choice(pool or scene["passages"])
    return _enrich_passage(scene, chosen)


def _enrich_passage(scene: dict[str, Any], passage: dict[str, Any]) -> dict[str, Any]:
    from .learning_notes import (
        build_vocab_map,
        extract_grammar_notes,
        match_phrases_for_sentences,
    )

    sentences = passage["sentences"]
    full_text = " ".join(sentences)
    words = full_text.split()
    raw_keywords = passage.get("keywords", {})
    return {
        "id": passage["id"],
        "scene_id": scene["id"],
        "scene_label": scene["label"],
        "unit_ref": scene["unit_ref"],
        "level": passage.get("level", scene["level"]),
        "grammar": passage.get("grammar", "Power Up L2–3"),
        "title": passage["title"],
        "sentences": sentences,
        "full_text": full_text,
        "word_count": len(words),
        "keywords": raw_keywords,
        "vocab": build_vocab_map(raw_keywords),
        "phrases": match_phrases_for_sentences(sentences),
        "grammar_notes": extract_grammar_notes(sentences),
        "generated": passage.get("generated", False),
    }
