# mime

Reads and writes mail messages for Foundation programs.

- `Read` reads a message with all its parts. It never fails, for real mail has all kinds of mistakes.
- A `Part` has `Headers`, unpacked `Data`, and `Parts` within. `Text` gives its words in UTF-8, whatever set of characters they were
  written in. `Find` gets the words to show, `EachLeaf` visits all parts, and `FileName` and `IsAttachment` tell about files.
- `NewLetter` makes a message: words, a web page, files, pictures within the page. `Write` gives it as it goes on its way, in short
  lines of ASCII, and `Recipients` tells who gets it.
- `ParseAddresses` reads lists of addresses with names, comments and groups.
- `ParseField` reads values such as `text/plain; charset=utf-8`, also with long and with foreign settings.
- `DecodeWords` and `EncodeWords` turn words such as `=?utf-8?q?caf=C3=A9?=` into letters and back.
- `DecodeBase64`, `EncodeBase64`, `DecodeQuoted` and `EncodeQuoted` unpack and pack contents.

`Write` refuses names, subjects and addresses that would add lines of their own to a message.

## Use

```
dependency mime ^0.1.0 registry foundation
dependency octets ^0.1.2 registry foundation
```

```foundation
import mime
import octets

fn main() i32 {
    const anna = mime.Named("Anna", "anna@example.com")
    var letter = mime.NewLetter(anna, "The café")
    letter.To.Push(mime.To("bert@example.com"))
    letter.Text = "See you there."
    const map = octets.FromText("a map")
    letter.Attachments.Push(mime.NewAttachment("map.txt", "text/plain", map))
    const data = letter.Write() else reason {
        print(reason)
        return 1
    }
    const read = mime.Read(data)
    print(read.Headers.Get("Subject"))
    const words = read.Find("text/plain") else {
        return 1
    }
    print(words)
    0
}
```

The messages in `testdata` come from the `email` module of Python, written by `gen/main.py`. Letters of this package were read back
with Python and with Go.

## License

MIT OR Apache-2.0.
