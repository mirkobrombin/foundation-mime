"""Writes messages with the email module of Python, and what it reads in them.

Usage: main.py > testdata/messages.txt

Each line holds a message in hex and a list of its parts: depth, type, name of
the file and contents, separated by a slash.
"""

import email
import email.policy
import random
from email import encoders
from email.header import Header
from email.message import EmailMessage
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart

random.seed(11)
WORDS = ["hello", "caffè", "Straße", "日本語", "привет", "a,b", 'x"y', "one", "😀"]
SETS = {
    "iso-8859-1": "déjà vu",
    "windows-1251": "привет мир",
    "iso-2022-jp": "日本語 テスト",
    "shift_jis": "日本語 テスト",
    "euc-kr": "한국어",
    "gb2312": "中文",
}


def words(count):
    return " ".join(random.choice(WORDS) for _ in range(count))


def new():
    out = EmailMessage()
    out["Subject"] = words(random.randrange(1, 12))
    way = random.choice(["base64", "quoted-printable"])
    out.set_content("\n".join(words(9) for _ in range(3)) + "\n", cte=way)
    if random.random() < 0.5:
        out.add_alternative("<p>" + words(5) + "</p>\n", subtype="html")
    data = random.randbytes(random.randrange(60))
    out.add_attachment(
        data, maintype="image", subtype="png", filename=words(5)
    )
    if random.random() < 0.3:
        inner = EmailMessage()
        inner["Subject"] = "inner"
        inner.set_content(words(3) + "\n")
        out.add_attachment(inner)
    return out


def old():
    name = random.choice(list(SETS))
    out = MIMEMultipart()
    out["Subject"] = str(Header(SETS[name], name))
    part = MIMEBase("text", "plain", charset=name)
    part.set_payload((SETS[name] + " = \r\nend").encode(name))
    random.choice([encoders.encode_base64, encoders.encode_quopri])(part)
    part.add_header(
        "Content-Disposition", "attachment", filename=("utf-8", "", words(3))
    )
    out.attach(part)
    return out


def show(part, depth, out):
    kind = part.get_content_type()
    data = b""
    if not part.is_multipart():
        data = part.get_payload(decode=True)
        if kind.startswith("text/"):
            data = data.decode(part.get_content_charset()).encode()
    name = (part.get_filename() or "").encode().hex()
    out.append(f"{depth} {kind} {name}- {data.hex()}-")
    inner = part.get_payload() if part.is_multipart() else []
    for one in inner:
        show(one, depth + 1, out)


for number in range(24):
    data = (new() if number % 2 else old()).as_bytes(policy=email.policy.SMTP)
    read = email.message_from_bytes(data, policy=email.policy.default)
    lines = []
    show(read, 0, lines)
    subject = str(read["Subject"]).encode().hex()
    print(data.hex() + "/" + subject + "/" + "/".join(lines))
