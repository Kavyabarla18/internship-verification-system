"""Put this file in the internship-checker folder and run: python fix.py"""
from pathlib import Path

def patch(file, old, new):
    p = Path(file)
    s = p.read_text(encoding="utf-8")
    if new in s:
        print("Already fixed:", file)
    elif old in s:
        p.with_name(p.name + ".bak").exists() or p.with_name(p.name + ".bak").write_text(s, encoding="utf-8")
        p.write_text(s.replace(old, new, 1), encoding="utf-8")
        print("Fixed:", file)
    else:
        print("NOT FOUND, send me this file:", file)

# 1. Never score a page that could not be read
patch("app/detector.py", "p = None if trusted else model_probability(text)",
      "p = None if trusted or len(text) < 200 else model_probability(text)")
patch("app/detector.py", '    if trusted and not d["fees"]:\n',
      '''    if trusted and len(text) < 200:
        verdict, reasons = "Official domain, fees not checked", [f"{d['host']} is an official domain, but the page text could not be read."]
    elif trusted and not d["fees"]:
''')

# 2. Also read the description and job data hidden in the page
patch("app/features.py", '    texts, pages = [soup.get_text(" ", strip=True)], [url]\n',
      '''    hidden = [m.get("content", "") for m in soup.select('meta[name="description"]')]
    hidden += [s.string or "" for s in soup.select('script[type="application/ld+json"]')]
    texts, pages = [" ".join([soup.get_text(" ", strip=True)] + hidden)], [url]
''')

# 3. Show the real chat error, and still answer in basic mode
patch("app/main.py", '''    except Exception:
        raise HTTPException(503, "Chat is unavailable. Check the API key and model.")''',
      '''    except Exception as e:
        print("CHAT ERROR:", repr(e))
        return {"reply": basic_reply(body.messages[-1].content)}''')
patch("app/main.py", "app = FastAPI()\n", '''app = FastAPI()

def basic_reply(q):
    words = ("fee", "pay", "certif", "certii", "money", "फीस", "शुल्क", "கட்டணம்", "ఫీజు")
    if any(w in q.lower() for w in words):
        text = ("My advice: do not pay yet. Genuine employers do not normally charge for selection or an internship certificate.\\n"
                "1. Check for the fee on the organisation's official website.\\n"
                "2. Confirm the offer with your college placement cell.\\n"
                "3. Never send money to a personal UPI ID.\\n"
                "If you already paid and suspect fraud, call 1930 or report at cybercrime.gov.in.")
    else:
        text = "I can give basic fee safety advice right now. Please ask about a fee or payment."
    return text + "\\n(Basic mode: the AI chat is not connected.)"
''')

# 4. Let the chatbot know which site was just checked
patch("static/index.html", "d.reasons.concat(",
      "history.push({role:'user',content:('I checked '+$('u').value+'. Result: '+d.verdict+'. '+d.reasons.join(' ')).slice(0,3900)});d.reasons.concat(")

# 5. Experienced counsellor style
patch("app/agent.py", "Verdicts are estimates, not proof.",
      "Give the direct answer first, then the reason and next steps, in under 120 words.\nVerdicts are estimates, not proof.")

# 6. Add IBM as an official domain
csv = Path("data/internships.csv")
s = csv.read_text(encoding="utf-8")
if ",ibm.com," not in s:
    csv.write_text(s.rstrip() + "\nIBM Careers,https://www.ibm.com/careers,ibm.com,Company careers page,Check each listing,,Check each listing,,\n", encoding="utf-8")
    print("Added IBM Careers")
