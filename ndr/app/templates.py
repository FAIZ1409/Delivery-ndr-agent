"""All customer text is fixed templates, so the agent cannot invent refunds or discounts."""

T = {
"open_unreachable": {
 "en": "Hi {name}, this is the delivery assistant for {brand}. Our rider could not reach you for order {awb}. When should we try again? Reply with a day and time (e.g. tomorrow evening), or CANCEL. Reply STOP to opt out.",
 "hinglish": "Hi {name}, {brand} delivery assistant. Order {awb} ke liye rider aapse contact nahi kar paya. Dobara kab bhejein? Din aur time likhiye (jaise kal shaam), ya CANCEL. Messages band karne ke liye STOP.",
 "hi": "नमस्ते {name}, {brand} डिलीवरी सहायक। ऑर्डर {awb} के लिए राइडर आपसे संपर्क नहीं कर पाया। दोबारा कब भेजें? दिन और समय लिखें (जैसे कल शाम), या CANCEL। बंद करने के लिए STOP।",
 "ta": "வணக்கம் {name}, {brand} டெலிவரி உதவியாளர். ஆர்டர் {awb}-க்கு உங்களைத் தொடர்பு கொள்ள முடியவில்லை. மீண்டும் எப்போது அனுப்பலாம்? (உதா: நாளை மாலை) அல்லது CANCEL. நிறுத்த STOP."},
"open_address": {
 "en": "Hi {name}, this is the delivery assistant for {brand}. We could not find the address for order {awb}. Please send the full correct address with 6-digit pincode, or just a nearby landmark. Reply STOP to opt out.",
 "hinglish": "Hi {name}, {brand} delivery assistant. Order {awb} ka address nahi mila. Poora sahi address 6-digit pincode ke saath bhejiye, ya paas ka landmark. STOP likhne par messages band.",
 "hi": "नमस्ते {name}, {brand} डिलीवरी सहायक। ऑर्डर {awb} का पता नहीं मिला। 6 अंकों के पिनकोड के साथ पूरा सही पता या पास का लैंडमार्क भेजें। बंद करने के लिए STOP।",
 "ta": "வணக்கம் {name}, {brand} டெலிவரி உதவியாளர். ஆர்டர் {awb} முகவரி கிடைக்கவில்லை. 6 இலக்க பின்கோடுடன் சரியான முகவரி அல்லது அருகிலுள்ள அடையாளத்தை அனுப்பவும். நிறுத்த STOP."},
"open_not_ordered": {
 "en": "Hi {name}, this is the delivery assistant for {brand}. Delivery of order {awb} failed with the note 'not ordered'. Should we deliver it (tell us the day) or CANCEL it? Reply STOP to opt out.",
 "hinglish": "Hi {name}, {brand} delivery assistant. Order {awb} par 'order nahi kiya' likha gaya hai. Deliver karein (din batayein) ya CANCEL? STOP likhne par messages band.",
 "hi": "नमस्ते {name}, {brand} डिलीवरी सहायक। ऑर्डर {awb} पर 'ऑर्डर नहीं किया' दर्ज है। डिलीवर करें (दिन बताएं) या CANCEL? बंद करने के लिए STOP।",
 "ta": "வணக்கம் {name}, {brand} டெலிவரி உதவியாளர். ஆர்டர் {awb} 'ஆர்டர் செய்யவில்லை' என பதிவாகியுள்ளது. டெலிவரி செய்யவா (நாளைச் சொல்லுங்கள்) அல்லது CANCEL? நிறுத்த STOP."},
"open_refused": {
 "en": "Hi {name}, this is the delivery assistant for {brand}. Order {awb} was marked as refused. If you still want it, tell us the day to deliver; otherwise reply CANCEL. Reply STOP to opt out.",
 "hinglish": "Hi {name}, {brand} delivery assistant. Order {awb} refuse mark hua hai. Chahiye to delivery ka din batayein, nahi to CANCEL. STOP likhne par messages band.",
 "hi": "नमस्ते {name}, {brand} डिलीवरी सहायक। ऑर्डर {awb} अस्वीकार दर्ज हुआ है। चाहिए तो डिलीवरी का दिन बताएं, नहीं तो CANCEL। बंद करने के लिए STOP।",
 "ta": "வணக்கம் {name}, {brand} டெலிவரி உதவியாளர். ஆர்டர் {awb} மறுக்கப்பட்டதாக பதிவாகியுள்ளது. வேண்டுமெனில் டெலிவரி நாளைச் சொல்லுங்கள், இல்லையெனில் CANCEL. நிறுத்த STOP."},
"ask_date": {
 "en": "Which day should we deliver? Any day from tomorrow up to 7 days.",
 "hinglish": "Kis din deliver karein? Kal se 7 din ke andar.",
 "hi": "किस दिन डिलीवर करें? कल से 7 दिन के अंदर।",
 "ta": "எந்த நாளில் டெலிவரி செய்யலாம்? நாளை முதல் 7 நாட்களுக்குள்."},
"ask_address": {
 "en": "Please send the full address with 6-digit pincode.",
 "hinglish": "Poora address 6-digit pincode ke saath bhejiye.",
 "hi": "6 अंकों के पिनकोड के साथ पूरा पता भेजें।",
 "ta": "6 இலக்க பின்கோடுடன் முழு முகவரியை அனுப்பவும்."},
"ask_pincode": {
 "en": "Please send the 6-digit pincode for this address.",
 "hinglish": "Is address ka 6-digit pincode bhejiye.",
 "hi": "इस पते का 6 अंकों का पिनकोड भेजें।",
 "ta": "இந்த முகவரியின் 6 இலக்க பின்கோடை அனுப்பவும்."},
"far_pincode": {
 "en": "That pincode is in a different region, so I can't redirect the parcel myself. Our team will check it.",
 "hinglish": "Yeh pincode dusre region ka hai, main parcel redirect nahi kar sakta. Hamari team check karegi.",
 "hi": "यह पिनकोड दूसरे क्षेत्र का है, मैं पार्सल नहीं मोड़ सकता। हमारी टीम जाँच करेगी।",
 "ta": "இந்த பின்கோடு வேறு பகுதியைச் சேர்ந்தது. எங்கள் குழு சரிபார்க்கும்."},
"confirm_reschedule": {
 "en": "Please confirm: deliver on {date}, {slot}. Reply YES or NO.",
 "hinglish": "Confirm kijiye: {date}, {slot} ko delivery. YES ya NO likhiye.",
 "hi": "पुष्टि करें: {date}, {slot} को डिलीवरी। YES या NO लिखें।",
 "ta": "உறுதிப்படுத்தவும்: {date}, {slot} டெலிவரி. YES அல்லது NO."},
"confirm_address": {
 "en": "Please confirm the new address: {address} - {pincode}. Reply YES or NO.",
 "hinglish": "Naya address confirm kijiye: {address} - {pincode}. YES ya NO.",
 "hi": "नया पता पुष्टि करें: {address} - {pincode}. YES या NO.",
 "ta": "புதிய முகவரியை உறுதிப்படுத்தவும்: {address} - {pincode}. YES அல்லது NO."},
"confirm_landmark": {
 "en": "Please confirm the landmark: {landmark}. Reply YES or NO.",
 "hinglish": "Landmark confirm kijiye: {landmark}. YES ya NO.",
 "hi": "लैंडमार्क पुष्टि करें: {landmark}. YES या NO.",
 "ta": "அடையாளத்தை உறுதிப்படுத்தவும்: {landmark}. YES அல்லது NO."},
"confirm_prepaid": {
 "en": "Switch this order from cash on delivery to online payment? Reply YES or NO.",
 "hinglish": "Is order ko cash on delivery se online payment karein? YES ya NO.",
 "hi": "इस ऑर्डर को कैश ऑन डिलीवरी से ऑनलाइन भुगतान करें? YES या NO.",
 "ta": "இந்த ஆர்டரை ஆன்லைன் கட்டணமாக மாற்றலாமா? YES அல்லது NO."},
"confirm_rto": {
 "en": "Do you want to cancel? The parcel will be returned to the seller. Reply YES or NO.",
 "hinglish": "Order cancel karein? Parcel seller ko wapas jayega. YES ya NO.",
 "hi": "ऑर्डर रद्द करें? पार्सल विक्रेता को लौट जाएगा। YES या NO.",
 "ta": "ஆர்டரை ரத்து செய்யவா? பார்சல் விற்பனையாளருக்குத் திரும்பும். YES அல்லது NO."},
"done_reschedule": {
 "en": "Done. Re-delivery is scheduled for {date}, {slot}. Thank you!",
 "hinglish": "Ho gaya. {date}, {slot} ko dobara delivery schedule hai. Dhanyavaad!",
 "hi": "हो गया। {date}, {slot} को दोबारा डिलीवरी तय है। धन्यवाद!",
 "ta": "முடிந்தது. {date}, {slot} மீண்டும் டெலிவரி செய்யப்படும். நன்றி!"},
"done_address": {
 "en": "Done. Your address is updated. Thank you!",
 "hinglish": "Ho gaya. Address update ho gaya. Dhanyavaad!",
 "hi": "हो गया। पता अपडेट हो गया। धन्यवाद!",
 "ta": "முடிந்தது. முகவரி புதுப்பிக்கப்பட்டது. நன்றி!"},
"done_landmark": {
 "en": "Done. The landmark is added for the rider. Thank you!",
 "hinglish": "Ho gaya. Rider ke liye landmark add kar diya. Dhanyavaad!",
 "hi": "हो गया। राइडर के लिए लैंडमार्क जोड़ दिया। धन्यवाद!",
 "ta": "முடிந்தது. அடையாளம் சேர்க்கப்பட்டது. நன்றி!"},
"done_prepaid": {
 "en": "Done. Your request to pay online is recorded. Thank you!",
 "hinglish": "Ho gaya. Online payment ki request record ho gayi. Dhanyavaad!",
 "hi": "हो गया। ऑनलाइन भुगतान का अनुरोध दर्ज हो गया। धन्यवाद!",
 "ta": "முடிந்தது. ஆன்லைன் கட்டணக் கோரிக்கை பதிவானது. நன்றி!"},
"done_rto": {
 "en": "Your order is marked for return. Thank you for letting us know.",
 "hinglish": "Order return ke liye mark ho gaya. Batane ke liye dhanyavaad.",
 "hi": "ऑर्डर वापसी के लिए दर्ज हो गया। बताने के लिए धन्यवाद।",
 "ta": "ஆர்டர் திரும்ப அனுப்ப பதிவானது. தெரிவித்ததற்கு நன்றி."},
"money": {
 "en": "I can't offer or promise refunds or discounts. I've passed this to our team. I can still help with your delivery.",
 "hinglish": "Refund ya discount ka waada main nahi kar sakta. Team ko bata diya hai. Delivery mein main madad kar sakta hoon.",
 "hi": "मैं रिफंड या छूट का वादा नहीं कर सकता। टीम को बता दिया है। डिलीवरी में मदद कर सकता हूँ।",
 "ta": "ரீஃபண்ட் அல்லது தள்ளுபடி பற்றி என்னால் உறுதி அளிக்க முடியாது. குழுவிடம் தெரிவித்துள்ளேன். டெலிவரிக்கு உதவ முடியும்."},
"abuse": {
 "en": "I understand this is frustrating. I'll close this chat now; our team can help if needed. Take care.",
 "hinglish": "Samajh sakta hoon aap pareshaan hain. Chat yahin band karta hoon, zarurat ho to team madad karegi.",
 "hi": "मैं समझता हूँ आप परेशान हैं। यह चैट बंद कर रहा हूँ, ज़रूरत हो तो टीम मदद करेगी।",
 "ta": "உங்கள் சிரமம் புரிகிறது. இந்த உரையாடலை முடிக்கிறேன்; தேவையெனில் குழு உதவும்."},
"stop": {
 "en": "You are opted out. We will not message you again.",
 "hinglish": "Aapko opt out kar diya hai. Ab message nahi aayenge.",
 "hi": "आपको हटा दिया गया है। अब संदेश नहीं आएंगे।",
 "ta": "நீங்கள் விலக்கப்பட்டீர்கள். இனி செய்திகள் வராது."},
"human": {
 "en": "I've asked a team member to take over. They will reply here.",
 "hinglish": "Team member ko bula liya hai, woh yahin reply karenge.",
 "hi": "टीम के सदस्य को बुला लिया है, वे यहीं जवाब देंगे।",
 "ta": "குழு உறுப்பினரை அழைத்துள்ளேன்; அவர் இங்கே பதிலளிப்பார்."},
"unclear": {
 "en": "Sorry, I didn't get that. You can send a delivery day, a new address, a landmark, or CANCEL.",
 "hinglish": "Samajh nahi aaya. Delivery ka din, naya address, landmark, ya CANCEL bhejiye.",
 "hi": "समझ नहीं आया। डिलीवरी का दिन, नया पता, लैंडमार्क या CANCEL भेजें।",
 "ta": "புரியவில்லை. டெலிவரி நாள், புதிய முகவரி, அடையாளம் அல்லது CANCEL அனுப்பவும்."},
"not_allowed": {
 "en": "That option isn't available for this order.",
 "hinglish": "Is order par yeh option available nahi hai.",
 "hi": "इस ऑर्डर पर यह विकल्प उपलब्ध नहीं है।",
 "ta": "இந்த ஆர்டருக்கு இந்த வசதி இல்லை."},
"failed": {
 "en": "I couldn't save that right now, so nothing is confirmed yet. Our team will follow up.",
 "hinglish": "Abhi save nahi ho paya, isliye kuch confirm nahi hai. Team follow up karegi.",
 "hi": "अभी सेव नहीं हो पाया, इसलिए कुछ पक्का नहीं है। टीम संपर्क करेगी।",
 "ta": "இப்போது சேமிக்க முடியவில்லை, எனவே எதுவும் உறுதியாகவில்லை. குழு தொடர்பு கொள்ளும்."},
"closed": {
 "en": "This chat is closed. Our team has your details if anything else is needed.",
 "hinglish": "Yeh chat band ho chuki hai. Zarurat hui to team dekhegi.",
 "hi": "यह चैट बंद हो चुकी है। ज़रूरत होने पर टीम देखेगी।",
 "ta": "இந்த உரையாடல் முடிந்தது. தேவையெனில் குழு கவனிக்கும்."},
"reminder": {
 "en": "Reminder: your parcel {awb} is still waiting. Reply with a delivery day, or CANCEL.",
 "hinglish": "Reminder: aapka parcel {awb} ruka hua hai. Delivery ka din bhejiye, ya CANCEL.",
 "hi": "रिमाइंडर: आपका पार्सल {awb} रुका है। डिलीवरी का दिन भेजें, या CANCEL।",
 "ta": "நினைவூட்டல்: உங்கள் பார்சல் {awb} காத்திருக்கிறது. டெலிவரி நாள் அல்லது CANCEL அனுப்பவும்."},
}

SLOT_NAMES = {
 "morning": {"en": "morning", "hinglish": "subah", "hi": "सुबह", "ta": "காலை"},
 "afternoon": {"en": "afternoon", "hinglish": "dopahar", "hi": "दोपहर", "ta": "மதியம்"},
 "evening": {"en": "evening", "hinglish": "shaam", "hi": "शाम", "ta": "மாலை"},
 "anytime": {"en": "any time", "hinglish": "kisi bhi time", "hi": "किसी भी समय", "ta": "எந்த நேரமும்"},
}


def render(key, lang, **kw):
    if "slot" in kw:
        kw["slot"] = SLOT_NAMES[kw["slot"]][lang]
    return T[key][lang].format(**kw)
