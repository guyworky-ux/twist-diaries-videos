import json,re,os
C="/home/claude/w/c/";M=C+"med2/"
SW=re.compile(r"^(fuck\w*|shit\w*|bitch\w*|ass|asshole|damn|nigga\w*|nigger\w*|dick|pussy|motherfuck\w*|bullshit|hell|goddamn)$",re.I)
def words(n):
    for p in (M+n+".words.json",C+"med/"+n+".words.json",C+n+".words.json"):
        if os.path.exists(p):return json.load(open(p))
    return []
def bleeps(n,a,b):
    out=[]
    for s,e,w in words(n):
        if a<=s<=b and SW.match(re.sub(r"[^\w]","",w)):out.append([round(s-0.04,2),round(e+0.04,2)])
    return out
BL={"kevinhart":[1380,0,540,420],"lebroncall":[1400,0,520,365],"cena":[1380,0,540,480],"mrbeast":[1380,0,540,430],"kaibringssavag":[1350,0,570,300],
"ye":[1420,0,500,300],"estonia":[1560,0,360,420],"lebronstream":[1580,0,340,300],"lebroncut":[1300,0,620,330],"lebron23":[1300,0,620,330],
"thumb":[1520,0,400,480],"kevinfeigethep":[1450,0,470,450],"drdoomtriedtoe":[1520,0,400,420]}
CR={"estonia":"Clip: twitch.tv/ishowspeed"}
def clip(n,a,b):
    return {"type":"clip","src":C+n+".mp4","t":[a,b],"credit":CR.get(n,"Clip: twitch.tv/kaicenat"),"blur":[BL[n]],"bleep":bleeps(n,a,b)}
def card(num,title,sub,bg,bt,narr):
    return {"type":"card","num":num,"title":title,"sub":sub,"bg":C+bg+".mp4","bg_t":bt,"narr":narr}
I=[clip("lebroncall",9.5,17.0),
card("0","WHEN CELEBRITIES PULL UP","ON STREAMERS","lebroncut",13.5,"When the biggest celebrities in the world pull up on a live stream, anything can happen. These are the moments people still talk about, straight from the streams."),
card("1","KEVIN HART MEETS THE STREAM","MAY 2024","kevinhart",20,"May twenty twenty-four. Kevin Hart joins Kai Cenat's stream, and Kai shows him how streaming works. Then Kevin sees himself on the monitor."),
clip("kevinhart",0,23.7),
card("2","KEVIN HART FACETIMES LEBRON","JUNE 2024","lebroncall",13,"A few weeks later, Kevin Hart and Druski are back on Kai's stream. Kevin picks up his phone, and the person on the other end is LeBron James. Watch Druski."),
clip("lebroncall",0,29.5),
card("3","JOHN CENA'S TASTE TEST","OCTOBER 2024","cena",30,"October twenty twenty-four. John Cena sits down with Kai and Fanum to try a burger. What follows is a very serious debate about crunch versus sauce."),
clip("cena",22,59.6),
card("4","THE ICE BUCKET NOMINATION","APRIL 2025","mrbeast",20,"April twenty twenty-five. MrBeast nominates Kai for the ice bucket challenge. Kai takes it live, in a kiddie pool, in the middle of his house."),
clip("mrbeast",0,45),
card("5","21 SAVAGE'S PREDICTION","NOVEMBER 2022","kaibringssavag",5,"Back in November twenty twenty-two, 21 Savage joined Kai for a game of NBA 2K. He came with a prediction from a magic eight ball."),
clip("kaibringssavag",0,17),
card("6","A QUICK RUN-IN WITH YE","FEBRUARY 2025","ye",9,"February twenty twenty-five. Kai runs into Ye. The whole thing lasts about fifteen seconds."),
clip("ye",0,14.5),
card("7","SPEED MEETS A PRIME MINISTER","JULY 2025","estonia",16,"July twenty twenty-five. On his tour of Europe, IShowSpeed visits Estonia, and Prime Minister Kristen Michal teaches him how to say I love Estonia."),
clip("estonia",0,28.5),
card("8","KAI ASKS LEBRON","JUNE 2025","lebronstream",12,"June twenty twenty-five, at Fanatics Fest in New York. Kai finally asks LeBron James the big question. Would he ever come on an official stream?"),
clip("lebronstream",0.5,19.0),
card("9","LEBRON CUTS KAI'S LOCS","SEPTEMBER 2025","lebroncut",14,"September thirtieth, twenty twenty-five. The final day of Mafiathon three. Kai has just passed one million subscribers on Twitch, a record, and LeBron is there to cut off his locs, live."),
clip("lebroncut",0,34),
clip("lebron23",0,45),
card("10","THE AVENGERS STREAM","DECEMBER 2026","drdoomtriedtoe",38,"And this month, Kai's Road to Doomsday marathon ended with the cast of Avengers Doomsday. Kai tries on a gauntlet with Tom Holland, Marvel boss Kevin Feige pulls up, and Robert Downey Junior starts clicking things he should not click."),
clip("thumb",0,30),
clip("kevinfeigethep",13,44),
clip("drdoomtriedtoe",0,44),
card("","WHICH ONE WAS THE CRAZIEST?","TELL US IN THE COMMENTS","lebroncall",15,"Which pull-up was the craziest? Tell us in the comments, and subscribe for more streamer moments.")]
json.dump({"tts":"/home/claude/w/long/narr","speed":1.0,"items":I},open("/home/claude/w/long/spec.json","w"),indent=1)
print(sum(1 for i in I if i["type"]=="clip"),"clips");[print(i["src"].split("/")[-1],i["bleep"]) for i in I if i["type"]=="clip"]
