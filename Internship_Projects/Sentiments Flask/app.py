from flask import Flask, render_template, request
from textblob import TextBlob

app = Flask(__name__)

def analyze_sentiment(text):
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    subjectivity = blob.sentiment.subjectivity
    if polarity > 0:
        sentiment = "Positive"
    elif polarity == 0:
        sentiment = "Neutral"
    else:
        sentiment = "Negative"
    return sentiment, polarity, subjectivity

@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    if request.method == "POST":
        usertext = request.form["usertext"]
        sentiment, polarity, subjectivity = analyze_sentiment(usertext)
        result = {
            "text": usertext,
            "sentiment": sentiment,
            "polarity": polarity,
            "subjectivity": subjectivity
        }
    return render_template("index.html", result=result)

if __name__ == "__main__":
    app.run(debug=True)
