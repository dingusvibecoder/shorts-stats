import tool
X = b'''<feed xmlns:yt="http://www.youtube.com/xml/schemas/2015" xmlns:media="http://search.yahoo.com/mrss/" xmlns="http://www.w3.org/2005/Atom"><entry><yt:videoId>abc</yt:videoId><title>Hi</title><link rel="alternate" href="https://www.youtube.com/shorts/abc"/><published>2026-01-01T00:00:00+00:00</published><media:group><media:community><media:starRating count="3"/><media:statistics views="42"/></media:community></media:group></entry></feed>'''
v, = tool.parse(X)
assert (v['views'], v['likes'], v['short'], v['id']) == (42, 3, True, 'abc')
good, bad = tool.score('Why Your Cat Only Wants THE Box 📦')[0], tool.score('MY NEW VIDEO THIS IS SO COOL PLEASE WATCH IT NOW #shorts #viral #fyp and subscribe')[0]
assert good > 75 > 40 > bad, (good, bad)
assert tool.advice(v, 3, 48, 1).startswith('**make another')
assert tool.advice(v, 3, 5, 1) == 'too early, wait'
print('ok', good, bad)
