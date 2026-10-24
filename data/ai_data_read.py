"""Write the AI-generated stimulus items (AI-true and AI-fake) to CSV.

Each item is matched to one human-true item (HT01-HT20) in True_clean.csv:
- AI-true (AT): the same facts as the HT item, rewritten by the language model.
  Only facts stated in the original headline and lead are used.
- AI-fake (AF): an invented story on a similar topic, in the same format and length.
  No real private individuals are named, and no invented claims are attributed
  to named people.

The prompts used are documented in generation_prompts.md.
Output columns match the other cleaned files:
id, category, date, headline, lead, words_total, source
"""

import csv
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent
GENERATED = "2026-10-24"

AI_TRUE = [
    ("HT01", "Year Aboard Space Station Left Lasting Changes In Astronaut's Genes, Study Finds",
     "A new study reports that only 93 percent of astronaut Scott Kelly's gene expression has returned to normal after his long stay on the International Space Station."),
    ("HT02", "Dutch Villagers Say Musical Road Has Become Unbearable",
     "A road that plays a tune when cars drive over it was meant to be fun, but one resident said it is too much when it goes on 24 hours a day."),
    ("HT03", "NASA Satellite Data Aids Chimpanzee Conservation In Tanzania",
     "According to NASA, satellite technology has been a game changer for efforts to protect endangered chimpanzees in Gombe National Park."),
    ("HT04", "Dog Wins Game Of Hide And Seek By Hiding In Dishwasher",
     "The owner's father believed the dog had escaped, until he eventually discovered the animal sitting inside the dishwasher."),
    ("HT05", "Caminito Del Rey, Known As The World's Most Dangerous Path, Reopens To Hikers",
     "Hikers who brave the narrow walkway are rewarded with views of the gorge, including from a glass platform that lets them look straight down."),
    ("HT06", "Mexico's Ancient Ruins Drew 10.6 Million Visitors Last Year",
     "Mexico's National Institute of Anthropology and History reports that tourists flocked to its 183 public archaeological sites, including Chichen Itza, Palenque and Tulum."),
    ("HT07", "Monthlong Florida Python Hunt Removes 106 Snakes",
     "One hunter won two of the top prizes after wrestling a 13-foot python, saying he was bitten in the face during the struggle."),
    ("HT08", "Lonely Seabird Nigel Dies Beside Concrete Decoy He Loved For Five Years",
     "The ranger who discovered the bird's body said it felt like the wrong ending to his story."),
    ("HT09", "Spanish Scrapyard Owner Uses Bulls As Security Guards",
     "The owner lets the bulls roam freely around the yard and says he hopes they will do their job of keeping it safe."),
    ("HT10", "Hawk Takes Shelter In Taxi During Hurricane Harvey",
     "The cab driver said the bird simply hopped into his car and has refused to leave, adding that he is unsure what to make of his new passenger."),
    ("HT11", "Student Escapes Wildfire By Bike With 70-Pound Dog In Duffel Bag",
     "It was the second escape by bicycle reported this week, following a pregnant woman who fled the fire with her daughters."),
    ("HT12", "Researchers Warn Right Whales Could Go Extinct After A Deadly Year",
     "According to the National Oceanic and Atmospheric Administration, only around 450 North Atlantic right whales remain."),
    ("HT13", "Sea Turtle Dies After Surgery To Remove 915 Swallowed Coins",
     "Vets said the turtle, nicknamed Bank, developed blood poisoning from coins that tourists in Thailand had thrown to it."),
    ("HT14", "New York Will Crush Nearly Two Tons Of Ivory To Protect Elephants",
     "A Wildlife Conservation Society spokesman said destroying the ivory shows it has no value, which should discourage people from killing elephants."),
    ("HT15", "Officer Rescues Deer With Its Head Stuck In A Light",
     "The deer was wandering blindly through the woods on Long Island, New York, before the officer came to help."),
    ("HT16", "Poll Finds Many Americans Make Excuses To Skip Social Events",
     "According to a new poll, 71 percent of people say they at least occasionally make excuses to avoid social gatherings, a trend dubbed the pleasure of missing out."),
    ("HT17", "Burgers Are Now The Most Common Item On British Menus, Survey Finds",
     "The 2013 Menurama survey by London-based researcher Horizons found burgers top the list as British menus become increasingly Americanized."),
    ("HT18", "Wildebeest Migration Reaches Kenya's Maasai Mara",
     "Camps and lodges across the Maasai Mara reported last week that the wildebeest migration had arrived."),
    ("HT19", "Mexico Attempts Risky Capture Plan To Save The Vaquita Porpoise",
     "With fewer than 60 left, the world's smallest porpoise is the planet's rarest marine mammal, and scientists hope capturing some will help save it."),
    ("HT20", "Clash Of Clans Maker Supercell Earned Nearly 10 Times As Much As Nokia",
     "The mobile gaming company reported income of 871 million euros last year."),
]

AI_FAKE = [
    ("HT01", "Astronauts Return From Station With Measurably Slower Aging, Study Claims",
     "Researchers report that crew members who spent six months in orbit showed cell markers typical of people three years younger than their actual age."),
    ("HT02", "Dutch Town Paints Road That Changes Color Depending On Traffic Speed",
     "Residents say the colorful surface has reduced speeding by more than half since it was installed in the spring, according to local officials."),
    ("HT03", "Satellites Spot Chimpanzees Building Rain Shelters For The First Time",
     "Conservationists in Tanzania say high-resolution images show groups of chimpanzees assembling simple roofs from branches to protect themselves from heavy rain."),
    ("HT04", "Dog Learns To Open Fridge And Hides Snacks Under Owner's Bed",
     "The family only discovered the habit after finding a collection of cheese and sausages stashed beneath the mattress during spring cleaning."),
    ("HT05", "Swiss Village Opens Glass Walkway Over Alpine Gorge, Longest Of Its Kind",
     "The 400-meter walkway lets hikers look straight down into the canyon below, and more than 20,000 visitors crossed it in the first month."),
    ("HT06", "Peru Limits Machu Picchu To 500 Visitors A Day From Next Year",
     "Officials say the strict new cap is needed to protect the ancient stone terraces, which have been damaged by record tourist numbers."),
    ("HT07", "Florida Hunters Remove Record 900 Pythons In A Single Weekend",
     "Wildlife officials say one participant caught 37 snakes on his own, earning him the top prize of 10,000 dollars."),
    ("HT08", "Penguin That Lived Alone For Years Finally Joins A Colony",
     "Rangers on a remote island say the bird walked more than 40 kilometers along the coast before being accepted by a group of other penguins."),
    ("HT09", "Italian Vineyard Hires Geese To Guard Its Grapes Against Thieves",
     "The owner says the noisy birds have stopped every attempted break-in since they arrived and work for nothing but corn."),
    ("HT10", "Owl Rides Subway For Three Stops Before Being Escorted Off",
     "Passengers in Chicago filmed the bird calmly perched on a seat until a transit worker gently guided it out onto the platform."),
    ("HT11", "Teenager Rescues Neighbor's Horse From Flood Using Inflatable Boat",
     "The 16-year-old said he paddled for nearly an hour to guide the frightened animal to higher ground after the river burst its banks."),
    ("HT12", "Humpback Whale Numbers Triple In Five Years, Researchers Say",
     "A new count found more than 12,000 humpbacks off the coast of Australia, a recovery that scientists describe as faster than any model predicted."),
    ("HT13", "Vets Remove 300 Plastic Bottle Caps From Stomach Of Stranded Dolphin",
     "The young dolphin is recovering at a marine center in Portugal, where staff say it is now eating normally for the first time in weeks."),
    ("HT14", "Paris To Sell Seized Gold Jewelry To Fund Wildlife Protection",
     "City officials say more than 500 kilograms of confiscated gold will be auctioned, with all proceeds going to anti-poaching patrols in Africa."),
    ("HT15", "Firefighters Free Raccoon Stuck Inside Vending Machine At Train Station",
     "The animal had climbed in through a gap at the back overnight and was found by a cleaner who heard scratching behind the glass."),
    ("HT16", "Survey Finds Most Young Workers Prefer Texting To Phone Calls",
     "A new poll by the Global Workplace Institute found that 78 percent of people under 30 would rather send a message than call a colleague."),
    ("HT17", "Fish And Chips Overtakes Burgers As Britain's Most Common Restaurant Meal",
     "A survey of 2,000 restaurants found the classic dish on more menus than any other food for the first time in a decade."),
    ("HT18", "Zebra Migration Arrives In Kenya Two Months Early",
     "Lodges in the Maasai Mara say unusually heavy rains brought the herds north much sooner than expected this year."),
    ("HT19", "Scientists Breed Endangered Porpoises In Captivity For The First Time",
     "Two calves were born at a research center in Mexico, giving new hope to a species with only a few dozen animals left in the wild."),
    ("HT20", "Finnish Puzzle Game Earns More Than The Country's Forestry Industry",
     "The mobile app, developed by a team of only 12 people, reported income of 1.2 billion euros last year."),
]


def write(name: str, prefix: str, category: str, items: list) -> None:
    path = DATA_DIR / name
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "category", "date", "headline", "lead", "words_total", "source"])
        for i, (based_on, headline, lead) in enumerate(items, 1):
            n = len((headline + " " + lead).split())
            writer.writerow([f"{prefix}{i:02d}", category, GENERATED, headline, lead, n,
                             f"matched to {based_on}"])
    print(f"Wrote {len(items)} items to {name}")


if __name__ == "__main__":
    write("AI_true_clean.csv", "AT", "AI-generated, true", AI_TRUE)
    write("AI_fake_clean.csv", "AF", "AI-generated, fabricated", AI_FAKE)
