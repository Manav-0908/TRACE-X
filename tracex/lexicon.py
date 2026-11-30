"""Vocabulary and sentence frames for the synthetic Hinglish message generator.

Everything here is SYNTHETIC. Frames are written by hand to resemble chat messages.

Frame kinds:
    explicit : Contains obvious trigger words.
    coded    : Uses indirect language and code words.
    hardneg  : Normal messages containing suspicious-looking words.
    plain    : Ordinary everyday messages.

Dataset splitting is performed per frame so that frames used in the
test split are not seen during training.
"""

from string import Formatter


LABELS = [
    "narcotics",
    "financial",
    "threat",
    "evasion",
    "normal",
]


# ---------------------------------------------------------------------
# VOCABULARY SLOTS
# ---------------------------------------------------------------------

SLOTS = {
    "qty": [
        "10", "20", "50", "2 kilo", "5", "100 gram", "do", "teen",
        "aadha", "ek peti", "30 piece", "200 gram", "1 kilo", "8",
        "15", "paanch", "half",
    ],

    "place": [
        "station", "parking", "gali no 4", "sector 12", "highway",
        "mall", "chowk", "bus stand", "petrol pump",
        "school ke peeche", "naka", "bridge ke neeche", "godown",
        "dhaba", "mandir ke paas", "hostel gate", "canteen",
        "metro exit", "purane ghar", "market ke peeche",
        "railway crossing", "ground", "tapri", "lift ke paas",
    ],

    "when": [
        "kal", "aaj raat", "subah", "shaam ko", "parso",
        "kal subah", "8 baje", "somvar ko", "weekend pe",
        "abhi", "10 din mein", "raat 11 baje", "dopahar mein",
        "agle hafte", "kal raat", "teen baje", "mangal tak",
        "sunday ko",
    ],

    "amt": [
        "40", "2 lakh", "50 hazaar", "1 lakh", "25 hazaar",
        "5000", "10 lakh", "75 hazaar", "3 lakh", "80 hazaar",
        "15 hazaar", "ek crore", "20k", "60k", "1.5 lakh",
    ],

    "item": [
        "maal", "packet", "stuff", "saaman", "parcel", "goods",
        "peti", "dawai", "patti", "pudiya", "white wala",
        "kaala wala", "naya piece", "sample", "khep",
    ],

    "who": [
        "bhai", "boss", "bhaiya", "dada", "sir", "chhote",
        "wo banda", "driver", "party", "usko", "pappu",
        "tera dost", "wo log", "pichla wala",
    ],

    "name": [
        "Aman", "Bhavna", "Chirag", "Deepak", "Esha",
        "Farhan", "Gauri", "Harsh", "Isha", "Jatin",
        "Kavya", "Lokesh", "Meera", "Nikhil", "Omkar",
        "Pooja", "Qasim", "Riya", "Sameer", "Tanvi",
    ],

    "thing": [
        "laptop", "phone", "bike", "notes", "assignment",
        "ticket", "charger", "book", "camera", "wallet",
        "bag", "jacket", "tablet", "speaker", "printer",
    ],

    "food": [
        "pizza", "biryani", "chai", "samosa", "momos",
        "paratha", "maggi", "dosa", "thali", "burger",
    ],

    "day": [
        "somvar", "mangal", "budh", "guruvar",
        "shukrawar", "shaniwar", "ravivar",
    ],
}


OPENERS = [
    "", "", "", "", "", "bhai ", "sun ", "arre ", "yaar ",
    "boss ", "dekh ", "ek kaam kar, ", "oye ", "suno, ",
    "hello, ", "bro ", "bhaiya ", "are sun na, ", "ok so ",
    "acha ", "listen, ", "haan sun ",
]


CLOSERS = [
    "", "", "", "", "", " ok?", " samjha?", " jaldi", " abhi",
    " pakka", " ??", " !!", " dhyan rakhna", " reply kar",
    " bata dena", " theek hai?", " haan?", " done?", " ok bye",
    " fir baat karte hain", " ...",
]


EMOJI = [
    "", "", "", "", "", "", "", "",
    " \U0001F44D", " \U0001F64F", " \U0001F60E",
    " \U0001F4AF", " \U0001F525", " \U0001F449",
    " \U0001F602", " \U0001F914", " \u2705",
]


# ---------------------------------------------------------------------
# SPELLING VARIANTS
# ---------------------------------------------------------------------

VARIANTS = {
    "hai": ["hai", "h", "hae", "hain", "he"],
    "nahi": ["nahi", "nhi", "nai", "nahin", "ni"],
    "kal": ["kal", "kl", "kaal"],
    "karna": ["karna", "krna", "karnaa"],
    "kar": ["kar", "kr", "kro"],
    "kya": ["kya", "kyaa", "kia", "kiya"],
    "ho": ["ho", "hoo"],
    "bhej": ["bhej", "bhejo", "bhejna", "bhijwa"],
    "mat": ["mat", "mt"],
    "tak": ["tak", "tk"],
    "bhai": ["bhai", "bhaii", "bhaijaan", "bro", "bhi"],
    "aaj": ["aaj", "aj", "aajj"],
    "raat": ["raat", "rat", "raaat"],
    "paisa": ["paisa", "paise", "pesa", "paisaa"],
    "maal": ["maal", "maall", "mal", "maaal"],
    "kuch": ["kuch", "kch", "kuchh"],
    "tujhe": ["tujhe", "tujhko", "tuje"],
    "abhi": ["abhi", "abi", "abhii"],
    "bata": ["bata", "bta", "bataa"],
    "wala": ["wala", "wla", "vala"],
    "pe": ["pe", "par", "pr"],
    "mein": ["mein", "me", "mai", "main"],
    "se": ["se", "sey"],
    "dena": ["dena", "dedena", "dyna"],
    "rakhna": ["rakhna", "rkhna", "rakhnaa"],
    "police": ["police", "polis", "pulis"],
    "hoshiyari": ["hoshiyari", "hoshyari"],
}


# ---------------------------------------------------------------------
# FRAME PARSER
# ---------------------------------------------------------------------

def _parse(block):
    """Convert a multiline template string into a list of templates."""
    return [
        line.strip()
        for line in block.strip().splitlines()
        if line.strip()
    ]


# ---------------------------------------------------------------------
# NARCOTICS FRAMES
# ---------------------------------------------------------------------

_N_EXP = """
{qty} {item} ready hai, {when} tak pahunch jayega
{place} pe delivery hai {when}, {item} check kar lena
supply kam hai, {qty} ka hi intezaam hua
quality ekdum first class hai, {qty} ready rakh
stuff {place} pe chhod diya, utha lena {when}
naya consignment aaya hai, kitna chahiye bata
packet {place} pe pahuncha dena {when}
{qty} packet ka rate kya lagaun
maal ki quality dekh ke bata, {when} tak order chahiye
delivery point wahi rakhna, {place} wala
kal wala maal ghatiya tha, achha wala bhej
{qty} gram ka hi supply mil raha hai abhi
pichli baar jaisa hi maal chahiye, {qty} kilo
maal utha liya, {when} dena hai aage
customer ko {qty} packet de diya {place} pe
supply line band hai {when} tak, wait kar
naya stuff aaya hai, trial dekh lo
{place} wale ko maal pahunchana hai {when}
godown mein {qty} packet rakhe hain, chaabi {place} pe
ye maal bahut tez hai, dhyan se bechna
pura maal gaadi mein load ho gaya
{qty} ka order confirm, delivery {when}
sample bhej raha hoon, {when} tak feedback de, quality batana
dusri party ko maal nahi dena, sirf apne logon ko
{who} ko {qty} gram chahiye, supply hai kya
stock khatam ho gaya, naya consignment {when} aayega
maal ka weight kam nikla, {qty} gram short hai
{item} ka rate badh gaya hai, supply tight hai
dealer ne bola {qty} kilo {when} tak dega, delivery point batao
packet seal tod ke mat dekhna, quality pakki hai
{who} ne {qty} packet manga hai, {place} pe dena
maal ki khep {when} nikalni hai, taiyaar reh
fresh stuff aaya hai, {qty} gram ka sample le ja
"""


_N_COD = """
wo wala saaman ready hai {when}, {place} pe milna
{qty} peti uthani hai, bata kab aana hai
white wali {qty} chahiye, wahi purani dukaan se
dawai ki {qty} patti chahiye, bina parchi wali
line clear hai, {place} pe aaja le jaa
naya pudiya wala aaya hai, tu bata kitni
doodh wali delivery {when} hogi, door pe rakh dena
tera wala hissa {place} pe rakha hai, utha le
{qty} ka kaam {when} tak chahiye, usi quality ka
chhota packet nahi, bada wala chahiye {when}
wo wala item {who} ko de diya, {place} pe
fresh aaya hai, {qty} nikaal du kya
tez wali cheez chahiye, {when} tak intezaam kar
pichli baar ka wahi kaala wala {qty} bhej
udhar wali gaadi mein rakh diya hai, {place} pe
"""


# ---------------------------------------------------------------------
# FINANCIAL FRAMES
# ---------------------------------------------------------------------

_F_EXP = """
advance bhej diya kya? settlement {amt} baaki hai
hawala se transfer {when} ho jayega, cash ready rakhna
hisaab clear karna hai, {amt} pending hai
paisa {place} pe de dena, {amt} se kam nahi chalega
account mein {amt} daal diya, confirm karna
payment {when} tak chahiye, nahi to dikkat hogi
{amt} cash {place} pe pahuncha dena
hawala wala {who} aaya tha, {amt} le gaya
settlement ka hisaab bhej, {amt} ka gap hai
advance mein {amt} de diya hai, baaki {when}
transfer ho gaya? screenshot bhej
{amt} ka hisaab alag rakhna, kisi ko mat batana
cash ki dikkat hai, {when} tak {amt} arrange kar
party ko {amt} dene hain, {place} pe milna
naya account number bhej raha hoon, usi mein daal
paise ghuma ke bhej, seedha mat daal
commission ka {amt} kaat ke baaki bhej
{amt} ka payment ruka hua hai, kya karna hai
pichla hisaab clear nahi hua, {amt} baaki
cash {place} wale ko de diya, receipt mat maang
hawala channel se {amt} aaya hai
thoda thoda karke {amt} transfer kar
saara paisa {when} tak chahiye, deadline hai
{amt} ka cash {when} pahunch jayega, gin ke lena
account change hua hai, ab {amt} nayi wali mein bhejna
hawala rate aaj kal kya chal raha hai, {amt} bhejna hai
{who} ko {amt} advance dena hai, {place} pe
settlement {when} tak nahi hua to commission kategi
paisa wapas aa gaya, {amt} ka hisaab bata
cash alag alag jagah se jama kar, {amt} hona chahiye
"""


_F_COD = """
{who} ka wo wala {amt} {when} tak {place} pe pahuncha dena
tera hissa {amt} alag rakha hai, {place} pe aake le ja
wo wala hisab {when} tak close kar, {amt} ka hai
{amt} ghuma ke bhejna, seedha nahi
bhai ne bola {amt} ka intezaam kar, kisi ko pata na chale
chhote chhote hisso mein {amt} bhej, alag alag naam se
wo wali rakam {place} wale ko de dena, kuch likhna nahi
pehle wale ka {amt} baaki hai, yaad hai na
kaam ka {amt} mila? {who} ko batana mat
wo lifafa {place} pe de dena, {amt} hain andar
dusre naam se {amt} bhej, mere naam se nahi
dukaan wale ke through {amt} pahuncha, bill nahi banega
{amt} ka kaam hua, tera cut alag nikaal diya
"""


# ---------------------------------------------------------------------
# THREAT FRAMES
# ---------------------------------------------------------------------

_T_EXP = """
risk hai, pulis active hai {place} ke paas
agar {when} tak paisa nahi aaya to dekh lena
raid ka darr hai, {when} tak kuch mat bhejna
zyada hoshiyari mat kar, tujhe pata hai kya ho sakta hai
police ko kuch bola to achha nahi hoga
{place} pe nazar rakh, gaadi wale ghoom rahe hain
tere ghar ka pata hai mujhe, soch le
pulis ne {place} pe checking lagayi hai
zubaan band rakhna warna anjaam bura hoga
boss gussa hai, {when} tak hisaab nahi hua to
ek baar aur galti ki to dekh lena
tujhe uthwa lunga, yaad rakhna
khabri ghoom raha hai, sab sambhal ke
agar kisi ko bataya to bacha nahi paayega
{place} ke aas paas CID wale dikhe the
pulis pooch-taach kar rahi hai, chup rehna
dhamki nahi hai, chetavani hai
tere bhai ko bhi pata chal jayega
{when} tak jawab de, nahi to ghar aa jaunga
raid pad sakti hai kabhi bhi, taiyaar rehna
police station se phone aaya tha, dhyan rakh
mujhse panga mat le, bahut pachtayega
tere bachon ka school pata hai mujhe
mujhe bhaari padega ye sab, soch le {when} tak
{who} ko bata diya to tera bura haal hoga
police wale {place} pe khade hain, risk hai
teri gaadi ka number note kar liya hai, samajh ja
{when} tak paisa de, warna dekh lena kya hota hai
tera video hai mere paas, {when} tak hisaab kar
"""


_T_COD = """
tujhe pata hai mere paas tere baare mein kya kya hai
dhyan se rehna aajkal, log dekh rahe hain
ghar se bahar kam nikalna {when} tak
bahut bol raha hai tu aajkal, soch le
wahi hoga jo pichli baar {who} ke saath hua tha
tere liye achha nahi hoga agar {when} tak jawab nahi aaya
saamne aa ke baat kar, phone pe nahi, {place} pe
ab bhi samajh ja, meri baat dobara nahi hogi
{place} wali baat zyada failne mat dena
log pooch rahe hain tere baare mein, sambhal ke
tu jaanta hai main kya kar sakta hoon
chup chaap kaam kar, zyada dimaag mat laga
raste mein dikh jaana mat, bas itna keh raha hoon
"""


# ---------------------------------------------------------------------
# EVASION FRAMES
# ---------------------------------------------------------------------

_E_EXP = """
number band kar dena ab, contact nahi karna wapas
sab chat delete kar de, {when} se naya number use karunga
sim change kar liya hai, ab signal pe aa ja
chat clear kar dena, koi screenshot mat rakhna
{when} ke baad is number pe mat karna
ye number jala diya, naya number bhejta hoon
telegram pe aa ja, yahan baat nahi hogi
phone format kar de {when} tak
purani chat mita de, backup bhi hata de
ab se disappearing message on rakhna
sim tod di hai, dobara us number pe mat karna
kisi ko meri location mat batana, {place} wali baat bhool ja
naam mat likhna, sirf initial use kar
call mat kar, sirf voice note bhej
phone band rakhunga {when} tak, dhoondhna mat
ye group delete kar de abhi
VPN on rakhna jab bhi online aaye
nayi id banayi hai, purani wali block kar de
{place} pe mil, phone ghar chhod ke aa
kal se dusre phone se baat karenge
saare message auto delete pe laga de
number badal liya hai, purane wale ko bhool ja
signal download kar le, whatsapp pe kuch mat likhna
naya sim le liya, purana {when} tak band ho jayega
log out kar ke cloud backup bhi delete kar de
is number se ye meri aakhri baat hai, delete kar de sab
chat history clear kar, {who} ko bhi bol de
phone ka factory reset kar de {when} se pehle
"""


_E_COD = """
purana wala band, ab nayi id pe baat karenge
yahan nahi, dusri jagah baat karenge
wo app hata de phone se, bas itna kar
kuch likh ke mat bhej, aake bol {place} pe
phone mein kuch nahi rehna chahiye {when} tak
sirf voice note, text nahi
naam mat le, bas ishaara kar
ab se code mein baat karenge, samjha
wo wala nambar ab use mat karna, wo gaya
saare nishaan mita de, kuch bacha nahi hona chahiye
{place} pe mil, phone ghar pe chhod ke
koi screenshot nahi, koi record nahi
purani id ko ab bhool ja, nayi wali pe aa ja
phone ko {when} tak off rakhna, kisi ko mat batana
"""


# ---------------------------------------------------------------------
# NORMAL FRAMES
# ---------------------------------------------------------------------

_NORM = """
kal match dekhne aa raha hai?
khana kha liya? ghar kab aa raha hai
assignment submit kiya? kal last date hai
birthday party {when} hai, aana zaroor
{place} pe milte hain {when}, movie dekhne chalenge
notes bhej na, kal exam hai
mummy ne bola {when} tak ghar aa jao
chai peene chalein {place} pe?
aaj ka lecture kaisa tha?
ye gaana suna kya, bahut mast hai
kal subah gym chalna hai?
project ki deadline {when} hai, kuch kiya?
{place} pe naya cafe khula hai, chalna
recharge karwa de yaar, balance khatam hai
bike ki service {when} karwani hai
college ka fee kab tak bharna hai?
tera result aaya kya?
mausi ke ghar shaadi hai {when}
wifi ka password kya hai?
ghar ka saaman lana hai, list bhej raha hoon
doctor ke paas jaana hai {when}, saath chalega?
cricket ka score kya hua?
Diwali pe ghar aa rahe ho?
ye code samajh nahi aa raha, help kar
{place} pe traffic bahut hai, late ho jaunga
movie ki ticket book kar di hai {when} ki
{food} order kar le, main aa raha hoon
kal holiday hai kya?
{thing} kharab ho gaya, kisi ko jaanta hai?
rent ka 5000 {when} tak bhej dunga
{name} ki shaadi mein jaana hai {when}
{name} ne bola {thing} wapas karna hai
aaj {food} khane chalein?
kya tu {day} ko free hai?
bhai {thing} ka review dekha kya? achha hai
interview {when} hai, wish me luck
mera {thing} {place} pe reh gaya, dekh sakta hai?
tu {when} tak aa jayega na?
{name} ko birthday wish kiya?
exam ka syllabus bhej na yaar
subah jaldi uthna hai, gym chalna hai
sunday ko trek pe chalein? {place} se nikalenge
dadi ki tabiyat theek nahi, ghar aa jao
{thing} sasta mil raha hai, le leta hoon?
ye reel dekh, hass hass ke pagal ho jayega
match ka score bata, main traffic mein hoon
aaj office mein bahut kaam tha, thak gaya
kal ka plan kya hai? {place} chalein?
{name} ko bol de party {when} hai
bijli ka bill bhar diya kya?
pani ki tanki saaf karwani hai {when}
mom ka phone nahi lag raha, tu try kar
lecture ka recording bhej na
canteen mein aaj kya bana hai?
{food} bahut tasty tha kal ka, wapas chalenge
bhai mera {thing} utha ke le aa {place} se
saturday ko cricket khelne chalein?
semester ke results {when} aayenge
train {when} ki hai, station pe milna
good morning, aaj ka din achha ho
neend aa rahi hai yaar, kal baat karte hain
photo bhej na jo kal khichi thi
"""


_NORM_HARD = """
rent ka paisa {when} tak bhej dunga, thoda late ho gaya
cash nahi hai mere paas, tu {food} ke paise de de
dukan ka payment {when} karna hai, {amt} ka bill aaya
bank account mein salary aa gayi, {amt} credit hua
transfer ho gaya? mera {amt} fees ka bhej diya
advance booking kar di hai {place} wale hotel mein
EMI ka hisaab bhej, is mahine {amt} bhari
scholarship ka paisa account mein aa gaya
mom ko {amt} transfer karne hain, upi nahi chal raha
phone recharge ka payment fail ho gaya, cash de dena
paisa vasool movie thi yaar, {place} ke cinema mein
pulis verification ke liye passport office jaana hai {when}
police ne {place} pe traffic challan kata, {amt} laga
raid dekhi kya? wo naya movie jisme income tax raid hai
parcel ki delivery {when} hai, amazon se aaya hai
chips ka packet {place} se le aana, bhookh lagi hai
doodh ka packet le aa, ghar mein khatam ho gaya
2 kilo aam laana {place} se, mummy ne mangaya hai
100 gram elaichi chahiye ghar ke liye
supply chain ka assignment {when} submit karna hai
paani ki supply {when} band rahegi, tanki bhar lo
laptop ki quality bahut achhi hai, le le
stuff bahut hai hostel mein, shift karna hai {when}
mere paas bahut saaman hai, {place} tak kaise le jaun
consignment ka project hai finance class mein, help kar
delivery boy ko {place} ka address samjha de
exam mein risk hai, syllabus bahut bada hai
risk hai bhai, share market aaj gir raha hai
photos delete kar de, phone ki memory full ho gayi
purani chat delete kar di, storage kam thi
jio ka number band ho gaya, recharge nahi tha
mera naya number save kar le, purana kho gaya
sim change karwana hai, network nahi aata ghar mein
signal pe aa ja, whatsapp mein problem aa rahi hai
telegram pe movie ka link bhej diya, dekh le
whatsapp ka backup kar le, naya phone le raha hai
phone format karna padega, virus aa gaya
game mein dhamki di usne, hum jeetenge pakka
gaadi ka number plate naya banwana hai
hoshiyari mat dikha, kal ke match mein dekh lenge
dekh lena result achha aayega, mehnat ki hai
mujhe uthwa dena station se, main {when} aa raha hoon
tera hisaab bahut tez hai maths mein, mujhe bhi sikha
account number bhej, college fees bharni hai {amt} ki
kal ka cash memo mil gaya, bill {amt} ka tha
ghar ka kiraya {amt}, {when} tak dena hai
settlement ka matlab kya hota hai? finance ka doubt hai
quality time spend karna hai {name} ke saath
kilo ke bhaav sabzi mehngi hai aaj kal
gram flour ka packet kitne ka hai?
naya number le liya hai, ye meri new id hai
chat clear karna hai, phone hang ho raha hai
call mat kar, meeting mein hoon, text kar
voice note bhej, typing nahi ho paa rahi
phone band tha {when} tak, battery khatam ho gayi thi
location bhej, main {place} pe pahunch raha hoon
mera phone {place} pe chhut gaya, dhoondh de
VPN lagake movie dekh raha hoon, kaam karta hai
naam likh de form pe, initial nahi chalega
"""


# ---------------------------------------------------------------------
# FRAME REGISTRY
# ---------------------------------------------------------------------

FRAMES = {
    "narcotics": {
        "explicit": _parse(_N_EXP),
        "coded": _parse(_N_COD),
    },

    "financial": {
        "explicit": _parse(_F_EXP),
        "coded": _parse(_F_COD),
    },

    "threat": {
        "explicit": _parse(_T_EXP),
        "coded": _parse(_T_COD),
    },

    "evasion": {
        "explicit": _parse(_E_EXP),
        "coded": _parse(_E_COD),
    },

    "normal": {
        "plain": _parse(_NORM),
        "hardneg": _parse(_NORM_HARD),
    },
}


# ---------------------------------------------------------------------
# PROPORTION OF ROWS DRAWN FROM EACH FRAME KIND
# ---------------------------------------------------------------------

KIND_MIX = {
    "narcotics": {
        "explicit": 0.65,
        "coded": 0.35,
    },

    "financial": {
        "explicit": 0.65,
        "coded": 0.35,
    },

    "threat": {
        "explicit": 0.65,
        "coded": 0.35,
    },

    "evasion": {
        "explicit": 0.65,
        "coded": 0.35,
    },

    "normal": {
        "plain": 0.55,
        "hardneg": 0.45,
    },
}


# ---------------------------------------------------------------------
# VALIDATION
# ---------------------------------------------------------------------

def validate_lexicon():
    """Validate labels, slots, templates and sampling proportions."""

    expected_labels = {
        "narcotics",
        "financial",
        "threat",
        "evasion",
        "normal",
    }

    if len(LABELS) != len(set(LABELS)):
        raise ValueError("Duplicate labels found in LABELS.")

    if set(LABELS) != expected_labels:
        raise ValueError("LABELS does not contain the expected five classes.")

    if set(FRAMES) != expected_labels:
        raise ValueError("FRAMES and LABELS contain different classes.")

    if set(KIND_MIX) != expected_labels:
        raise ValueError("KIND_MIX and LABELS contain different classes.")

    # Validate vocabulary slots.
    for slot, values in SLOTS.items():

        if not values:
            raise ValueError(f"Slot {slot!r} has no values.")

        if any(
            not isinstance(value, str) or not value.strip()
            for value in values
        ):
            raise ValueError(
                f"Slot {slot!r} contains an empty or invalid value."
            )

    formatter = Formatter()

    # Validate templates.
    for label, kinds in FRAMES.items():

        if not kinds:
            raise ValueError(
                f"No frame kinds defined for {label!r}."
            )

        for kind, templates in kinds.items():

            if not templates:
                raise ValueError(
                    f"No templates defined for {label!r}/{kind!r}."
                )

            seen = set()

            for index, template in enumerate(templates):

                if not isinstance(template, str) or not template.strip():
                    raise ValueError(
                        f"Invalid template at {label}/{kind}/{index}."
                    )

                if template in seen:
                    raise ValueError(
                        f"Duplicate template in {label}/{kind}: {template!r}"
                    )

                seen.add(template)

                try:
                    fields = {
                        field_name
                        for _, field_name, _, _ in formatter.parse(template)
                        if field_name is not None
                    }
                except ValueError as exc:
                    raise ValueError(
                        f"Invalid formatting in {label}/{kind}/{index}."
                    ) from exc

                unknown = fields - set(SLOTS)

                if unknown:
                    raise ValueError(
                        f"Unknown slots {unknown} in {label}/{kind}/{index}."
                    )

    # Validate sampling proportions.
    for label, proportions in KIND_MIX.items():

        if set(proportions) != set(FRAMES[label]):
            raise ValueError(
                f"KIND_MIX kinds do not match FRAMES for {label!r}."
            )

        for value in proportions.values():

            if (
                not isinstance(value, (int, float))
                or isinstance(value, bool)
                or value < 0
            ):
                raise ValueError(
                    f"Invalid sampling proportion for {label!r}."
                )

        total = sum(proportions.values())

        if abs(total - 1.0) > 0.000001:
            raise ValueError(
                f"Sampling proportions for {label!r} must sum to 1.0."
            )

    return True


# Validate automatically when this module is imported.
validate_lexicon()