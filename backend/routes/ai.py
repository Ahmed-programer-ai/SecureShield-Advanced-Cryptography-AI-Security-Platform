from flask import Blueprint, request, current_app
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_recall_fscore_support, accuracy_score
import math, re, os
from backend.database.db import get_db

ai_bp = Blueprint("ai", __name__)

URL_TEXTS = [
 ("https://www.microsoft.com/security",0),
 ("https://github.com/login",0),
 ("https://google.com/accounts",0),
 ("https://amazon.com/orders",0),
 ("https://wikipedia.org/wiki/Cryptography",0),
 ("https://bank.example.com/support",0),
 ("http://login-secure-update.com/verify",1),
 ("http://paypal-account-review.ru/login",1),
 ("https://bit.ly/free-prize-now",1),
 ("http://bank-security-alert.xyz/confirm",1),
 ("https://password-reset-required.info/account",1),
 ("http://192.168.1.10/paypal/login.php",1),
]

MESSAGE_TEXTS = [
 ("Your package has been delivered. Track in the official app.",0),
 ("The team meeting starts tomorrow at 10.",0),
 ("Can you review the attached document?",0),
 ("URGENT: verify your account or it will be closed",1),
 ("Congratulations, claim your prize now",1),
 ("Send gift cards to secure your account",1),
]


def train_model(samples):
    texts=[x[0] for x in samples]; labels=[x[1] for x in samples]
    vectorizer=TfidfVectorizer(analyzer="char_wb",ngram_range=(3,5))
    X=vectorizer.fit_transform(texts)
    X_train,X_test,y_train,y_test=train_test_split(X,labels,test_size=.25,random_state=42,stratify=labels)
    model=LogisticRegression(random_state=42).fit(X_train,y_train)
    pred=model.predict(X_test)
    precision,recall,f1,_=precision_recall_fscore_support(y_test,pred,average="binary",zero_division=0)
    return vectorizer,model,{"accuracy":accuracy_score(y_test,pred),
                             "precision":precision,"recall":recall,"f1_score":f1}


url_vectorizer,url_model,url_metrics=train_model(URL_TEXTS)
message_vectorizer,message_model,message_metrics=train_model(MESSAGE_TEXTS)


def password_strength(password):
    length=len(password)
    pools=sum(bool(re.search(pattern,password)) for pattern in (r"[a-z]",r"[A-Z]",r"\d",r"[^A-Za-z0-9]"))
    alphabet=sum([
        26 if re.search(r"[a-z]",password) else 0,
        26 if re.search(r"[A-Z]",password) else 0,
        10 if re.search(r"\d",password) else 0,
        33 if re.search(r"[^A-Za-z0-9]",password) else 0,
    ])
    entropy=0 if not password else length*math.log2(max(alphabet,1))
    common={"password","123456","qwerty","admin","letmein"}
    score=0
    if length>=8: score+=1
    if length>=12: score+=1
    if pools>=3: score+=1
    if pools==4: score+=1
    if entropy>=50: score+=1
    if password.lower() in common: score=0
    level=("Very Weak","Weak","Fair","Good","Strong","Very Strong")[score]
    recommendations=[]
    if length<12: recommendations.append("Use at least 12 characters")
    if pools<4: recommendations.append("Mix uppercase, lowercase, numbers, and symbols")
    if password.lower() in common: recommendations.append("Avoid common passwords")
    return {"length":length,"character_types":pools,"entropy_bits":round(entropy,2),
            "strength":level,"recommendations":recommendations}


@ai_bp.post("/phishing")
def phishing():
    data=request.get_json(silent=True) or {}; url=data.get("url","")
    if not url:
        return {"success":False,"error":"URL is required"},400
    x=url_vectorizer.transform([url])
    probability=float(url_model.predict_proba(x)[0][1])
    labels=url_model.classes_
    result="phishing" if probability>=.5 else "legitimate"
    indicators=[]
    if re.search(r"https?://(?:\d{1,3}\.){3}\d{1,3}",url): indicators.append("IP address used instead of domain")
    if re.search(r"@(.*)\.(?:ru|xyz|info)",url): indicators.append("Suspicious top-level domain")
    if any(w in url.lower() for w in ("login","verify","reset","secure-update","free-prize")): indicators.append("Sensitive-action keyword")
    if url.lower().startswith("http://"): indicators.append("No TLS encryption")
    risk="High" if probability>=.75 else "Medium" if probability>=.5 else "Low"
    with get_db(current_app.config["DATABASE"]) as db:
        db.execute("INSERT INTO ai_scans(category,result,confidence,risk_level) VALUES(?,?,?,?)",
                   ("phishing",result,probability,risk)); db.commit()
    return {"success":True,"classification":result,"confidence":round(probability,4),"risk_level":risk,
            "indicators":indicators,"metrics":url_metrics}


@ai_bp.post("/password")
def password():
    data=request.get_json(silent=True) or {}
    return {"success":True,"analysis":password_strength(data.get("password",""))}


@ai_bp.post("/message")
def message():
    data=request.get_json(silent=True) or {}; text=data.get("text","")
    if not text:
        return {"success":False,"error":"Message text is required"},400
    prob=float(message_model.predict_proba(message_vectorizer.transform([text]))[0][1])
    result="phishing" if prob>=.6 else "suspicious" if prob>=.4 else "safe"
    indicators=[w for w in ("urgent","account","prize","gift cards","password","verify") if w in text.lower()]
    with get_db(current_app.config["DATABASE"]) as db:
        db.execute("INSERT INTO ai_scans(category,result,confidence,risk_level) VALUES(?,?,?,?)",
                   ("message",result,prob,"Medium")); db.commit()
    return {"success":True,"classification":result,"confidence":round(prob,4),
            "indicators":indicators,"metrics":message_metrics}
