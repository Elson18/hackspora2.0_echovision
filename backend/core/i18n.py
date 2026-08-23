from typing import Dict, Any

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "en": {
        "COMPLAINT_NOT_FOUND": "Complaint not found.",
        "INVALID_CREDENTIALS": "Incorrect email or password.",
        "RATE_LIMIT_EXCEEDED": "Too many requests. Please wait before trying again.",
        "EMAIL_TAKEN": "An account with this email address already exists.",
        "USER_NOT_FOUND": "User associated with this token does not exist.",
        "USER_INACTIVE": "User account is deactivated.",
        "INVALID_TOKEN": "The token is invalid.",
        "EXPIRED_TOKEN": "The token has expired.",
        "TOKEN_ALREADY_USED": "This token has already been used.",
        
        # Status labels
        "SUBMITTED": "Submitted",
        "UNDER_REVIEW": "Under Review",
        "VERIFIED": "Verified",
        "ASSIGNED": "Assigned",
        "IN_PROGRESS": "In Progress",
        "RESOLVED": "Resolved",
        "CLOSED": "Closed",
        "REOPENED": "Reopened",
        "REJECTED": "Rejected",
        
        # Notification formats
        "ASSIGNMENT_NOTIFICATION": "Your complaint {complaint_id} has been assigned to the {dept_name}.",
        "RESOLUTION_NOTIFICATION": "Your complaint {complaint_id} has been resolved: {notes}",
        "COMPLAINT_SUBMITTED_TITLE": "Complaint Submitted",
        "COMPLAINT_SUBMITTED_MSG": "Your complaint {complaint_id} has been successfully submitted and is under review.",
        "COMPLAINT_VERIFIED_TITLE": "Complaint Verified",
        "COMPLAINT_VERIFIED_MSG": "Your complaint {complaint_id} has been verified by our team.",
        "COMPLAINT_ASSIGNED_TITLE": "Complaint Assigned",
        "COMPLAINT_ASSIGNED_MSG": "Your complaint {complaint_id} has been assigned to an officer.",
        "OFFICER_ASSIGNED_TITLE": "New Complaint Assigned",
        "OFFICER_ASSIGNED_MSG": "You have been assigned a new complaint {complaint_id} for resolution.",
        "STATUS_UPDATED_TITLE": "Complaint Status Updated",
        "STATUS_UPDATED_MSG": "Your complaint {complaint_id} status has changed to: {status}.",
        "COMPLAINT_RESOLVED_TITLE": "Complaint Resolved",
        "COMPLAINT_RESOLVED_MSG": "Your complaint {complaint_id} has been marked as RESOLVED. Please provide your feedback.",
        "COMPLAINT_REOPENED_TITLE": "Complaint Reopened",
        "COMPLAINT_REOPENED_MSG": "Complaint {complaint_id} has been reopened by the citizen.",
        "ADMIN_MESSAGE_TITLE": "Message from Administrator",
        "ADMIN_MESSAGE_MSG": "Regarding complaint {complaint_id}: {message_text}",
        
        # General Validation
        "REQUIRED_FIELD": "This field is required.",
    },
    "ta": {
        "COMPLAINT_NOT_FOUND": "இந்த புகார் கிடைக்கவில்லை.",
        "INVALID_CREDENTIALS": "தவறான மின்னஞ்சல் அல்லது கடவுச்சொல்.",
        "RATE_LIMIT_EXCEEDED": "அதிகப்படியான கோரிக்கைகள். மீண்டும் முயற்சிக்கும் முன் சிறிது நேரம் காத்திருக்கவும்.",
        "EMAIL_TAKEN": "இந்த மின்னஞ்சல் முகவரியில் ஏற்கனவே ஒரு கணக்கு உள்ளது.",
        "USER_NOT_FOUND": "இந்த டோக்கனுடன் தொடர்புடைய பயனர் இல்லை.",
        "USER_INACTIVE": "பயனர் கணக்கு முடக்கப்பட்டுள்ளது.",
        "INVALID_TOKEN": "டோக்கன் தவறானது.",
        "EXPIRED_TOKEN": "டோக்கன் காலாவதியானது.",
        "TOKEN_ALREADY_USED": "இந்த டோக்கன் ஏற்கனவே பயன்படுத்தப்பட்டது.",
        
        # Status labels
        "SUBMITTED": "சமர்ப்பிக்கப்பட்டது",
        "UNDER_REVIEW": "மதிப்பாய்வில் உள்ளது",
        "VERIFIED": "சரிபார்க்கப்பட்டது",
        "ASSIGNED": "ஒதுக்கப்பட்டது",
        "IN_PROGRESS": "பணியில் உள்ளது",
        "RESOLVED": "தீர்க்கப்பட்டது",
        "CLOSED": "மூடப்பட்டது",
        "REOPENED": "மீண்டும் திறக்கப்பட்டது",
        "REJECTED": "நிராகரிக்கப்பட்டது",
        
        # Notification formats
        "ASSIGNMENT_NOTIFICATION": "உங்கள் புகார் {complaint_id} {dept_name}க்கு ஒதுக்கப்பட்டுள்ளது.",
        "RESOLUTION_NOTIFICATION": "உங்கள் புகார் {complaint_id} தீர்க்கப்பட்டது: {notes}",
        "COMPLAINT_SUBMITTED_TITLE": "புகார் சமர்ப்பிக்கப்பட்டது",
        "COMPLAINT_SUBMITTED_MSG": "உங்கள் புகார் {complaint_id} வெற்றிகரமாக சமர்ப்பிக்கப்பட்டு பரிசீலனையில் உள்ளது.",
        "COMPLAINT_VERIFIED_TITLE": "புகார் சரிபார்க்கப்பட்டது",
        "COMPLAINT_VERIFIED_MSG": "உங்கள் புகார் {complaint_id} எங்கள் குழுவால் சரிபார்க்கப்பட்டது.",
        "COMPLAINT_ASSIGNED_TITLE": "புகார் ஒதுக்கப்பட்டது",
        "COMPLAINT_ASSIGNED_MSG": "உங்கள் புகார் {complaint_id} ஒரு அதிகாரிக்கு ஒதுக்கப்பட்டுள்ளது.",
        "OFFICER_ASSIGNED_TITLE": "புதிய புகார் ஒதுக்கப்பட்டது",
        "OFFICER_ASSIGNED_MSG": "தீர்வுக்காக உங்களுக்கு ஒரு புதிய புகார் {complaint_id} ஒதுக்கப்பட்டுள்ளது.",
        "STATUS_UPDATED_TITLE": "புகார் நிலை புதுப்பிக்கப்பட்டது",
        "STATUS_UPDATED_MSG": "உங்கள் புகார் {complaint_id} நிலை பின்வருமாறு மாற்றப்பட்டுள்ளது: {status}.",
        "COMPLAINT_RESOLVED_TITLE": "புகார் தீர்க்கப்பட்டது",
        "COMPLAINT_RESOLVED_MSG": "உங்கள் புகார் {complaint_id} தீர்க்கப்பட்டது என குறிக்கப்பட்டுள்ளது. தயவுசெய்து உங்கள் கருத்துக்களை வழங்கவும்.",
        "COMPLAINT_REOPENED_TITLE": "புகார் மீண்டும் திறக்கப்பட்டது",
        "COMPLAINT_REOPENED_MSG": "புகார் {complaint_id} குடிமகனால் மீண்டும் திறக்கப்பட்டது.",
        "ADMIN_MESSAGE_TITLE": "நிர்வாகியிடமிருந்து செய்தி",
        "ADMIN_MESSAGE_MSG": "புகார் {complaint_id} தொடர்பாக: {message_text}",
        
        # General Validation
        "REQUIRED_FIELD": "இப்புலம் தேவையானது.",
    },
    "hi": {
        "COMPLAINT_NOT_FOUND": "शिकायत नहीं मिली।",
        "INVALID_CREDENTIALS": "गलत ईमेल या पासवर्ड।",
        "RATE_LIMIT_EXCEEDED": "बहुत सारे अनुरोध। फिर से प्रयास करने से पहले कृपया प्रतीक्षा करें।",
        "EMAIL_TAKEN": "इस ईमेल पते वाला खाता पहले से मौजूद है।",
        "USER_NOT_FOUND": "इस टोकन से संबद्ध उपयोगकर्ता मौजूद नहीं है।",
        "USER_INACTIVE": "उपयोगकर्ता खाता निष्क्रिय कर दिया गया है।",
        "INVALID_TOKEN": "टोकन अमान्य है।",
        "EXPIRED_TOKEN": "टोकन की अवधि समाप्त हो गई है।",
        "TOKEN_ALREADY_USED": "यह टोकन पहले ही उपयोग किया जा चुका है।",
        
        # Status labels
        "SUBMITTED": "जमा किया गया",
        "UNDER_REVIEW": "समीक्षा के अधीन",
        "VERIFIED": "सत्यापित",
        "ASSIGNED": "सौंप दिया गया",
        "IN_PROGRESS": "कार्य प्रगति पर है",
        "RESOLVED": "समाधान हो गया",
        "CLOSED": "बंद कर दिया गया",
        "REOPENED": "पुनः खोला गया",
        "REJECTED": "अस्वीकार कर दिया गया",
        
        # Notification formats
        "ASSIGNMENT_NOTIFICATION": "आपकी शिकायत {complaint_id} को {dept_name} को सौंप दिया गया है।",
        "RESOLUTION_NOTIFICATION": "आपकी शिकायत {complaint_id} का समाधान हो गया है: {notes}",
        "COMPLAINT_SUBMITTED_TITLE": "शिकायत जमा हो गई",
        "COMPLAINT_SUBMITTED_MSG": "आपकी शिकायत {complaint_id} सफलतापूर्वक जमा कर दी गई है और समीक्षा के अधीन है।",
        "COMPLAINT_VERIFIED_TITLE": "शिकायत सत्यापित",
        "COMPLAINT_VERIFIED_MSG": "आपकी शिकायत {complaint_id} हमारी टीम द्वारा सत्यापित की गई है।",
        "COMPLAINT_ASSIGNED_TITLE": "शिकायत आवंटित",
        "COMPLAINT_ASSIGNED_MSG": "आपकी शिकायत {complaint_id} एक अधिकारी को आवंटित की गई है।",
        "OFFICER_ASSIGNED_TITLE": "नई शिकायत आवंटित",
        "OFFICER_ASSIGNED_MSG": "आपको समाधान के लिए एक नई शिकायत {complaint_id} आवंटित की गई है।",
        "STATUS_UPDATED_TITLE": "शिकायत स्थिति अपडेट की गई",
        "STATUS_UPDATED_MSG": "आपकी शिकायत {complaint_id} की स्थिति बदलकर {status} हो गई है।",
        "COMPLAINT_RESOLVED_TITLE": "शिकायत हल हो गई",
        "COMPLAINT_RESOLVED_MSG": "आपकी शिकायत {complaint_id} को हल घोषित किया गया है। कृपया अपनी प्रतिक्रिया दें।",
        "COMPLAINT_REOPENED_TITLE": "शिकायत पुन: खोली गई",
        "COMPLAINT_REOPENED_MSG": "शिकायत {complaint_id} नागरिक द्वारा पुन: खोली गई है।",
        "ADMIN_MESSAGE_TITLE": "प्रशासक से संदेश",
        "ADMIN_MESSAGE_MSG": "शिकायत {complaint_id} के संबंध में: {message_text}",
        
        # General Validation
        "REQUIRED_FIELD": "यह फ़ील्ड आवश्यक है।",
    },
    "te": {
        "COMPLAINT_NOT_FOUND": "ఫిర్యాదు కనుగొనబడలేదు.",
        "INVALID_CREDENTIALS": "తప్పు ఇమెయిల్ లేదా పాస్‌వర్డ్.",
        "RATE_LIMIT_EXCEEDED": "ఎక్కువ అభ్యర్థనలు. దయచేసి మళ్లీ ప్రయత్నించే ముందు వేచి ఉండండి.",
        
        # Status labels
        "SUBMITTED": "సమర్పించబడింది",
        "UNDER_REVIEW": "సమీక్షలో ఉంది",
        "VERIFIED": "ధృవీకరించబడింది",
        "ASSIGNED": "కేటాయించబడింది",
        "IN_PROGRESS": "పని పురోగతిలో ఉంది",
        "RESOLVED": "పరిష్కరించబడింది",
        "CLOSED": "మూసివేయబడింది",
        "REOPENED": "తిరిగి తెరవబడింది",
        "REJECTED": "తిరస్కరించబడింది",
    },
    "kn": {
        "COMPLAINT_NOT_FOUND": "ದೂರು ಕಂಡುಬಂದಿಲ್ಲ.",
        "INVALID_CREDENTIALS": "ತಪ್ಪು ಇಮೇಲ್ ಅಥವಾ ಪಾಸ್‌ವರ್ಡ್.",
        "RATE_LIMIT_EXCEEDED": "ಹಲವು ವಿನಂತಿಗಳು. ದಯವಿಟ್ಟು ಮತ್ತೊಮ್ಮೆ ಪ್ರಯತ್ನಿಸುವ ಮೊದಲು ಕಾಯಿರಿ.",
        
        # Status labels
        "SUBMITTED": "ಸಲ್ಲಿಸಲಾಗಿದೆ",
        "UNDER_REVIEW": "ಪರಿಶೀಲನೆಯಲ್ಲಿದೆ",
        "VERIFIED": "ಪರಿಶೀಲಿಸಲಾಗಿದೆ",
        "ASSIGNED": "ನಿಯೋಜಿಸಲಾಗಿದೆ",
        "IN_PROGRESS": "ಕೆಲಸ ಪ್ರಗತಿಯಲ್ಲಿದೆ",
        "RESOLVED": "ಪರಿಹರಿಸಲಾಗಿದೆ",
        "CLOSED": "ಮುಚ್ಚಲಾಗಿದೆ",
        "REOPENED": "ಮರುತೆರೆಯಲಾಗಿದೆ",
        "REJECTED": "ತಿರಸ್ಕರಿಸಲಾಗಿದೆ",
    },
    "ml": {
        "COMPLAINT_NOT_FOUND": "പരാതി കണ്ടെത്താനായില്ല.",
        "INVALID_CREDENTIALS": "തെറ്റായ ഇമെയിൽ അല്ലെങ്കിൽ പാസ്‌വേഡ്.",
        "RATE_LIMIT_EXCEEDED": "വളരെയധികം അഭ്യർത്ഥനകൾ. വീണ്ടും ശ്രമിക്കുന്നതിന് മുൻപ് ദയവായി കാത്തിരിക്കുക.",
        
        # Status labels
        "SUBMITTED": "സമർപ്പിച്ചു",
        "UNDER_REVIEW": "പരിശോധനയിലാണ്",
        "VERIFIED": "സ്ഥിരീകരിച്ചു",
        "ASSIGNED": "നിയോഗിച്ചു",
        "IN_PROGRESS": "നടന്നുകൊണ്ടിരിക്കുന്നു",
        "RESOLVED": "പരിഹരിച്ചു",
        "CLOSED": "അടച്ചു",
        "REOPENED": "വീണ്ടും തുറന്നു",
        "REJECTED": "നിരസിച്ചു",
    }
}

def translate(key: str, lang: str = "en", **kwargs: Any) -> str:
    lang_code = lang.lower() if lang else "en"
    if lang_code not in TRANSLATIONS:
        lang_code = "en"
        
    translations_dict = TRANSLATIONS[lang_code]
    text = translations_dict.get(key)
    
    if text is None and lang_code != "en":
        # Fallback to English
        text = TRANSLATIONS["en"].get(key)
        
    if text is None:
        # Final fallback return original key
        text = key
        
    try:
        return text.format(**kwargs)
    except Exception:
        return text
