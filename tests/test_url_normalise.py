from lib.url_normalise import normalise_linkedin

def test_strips_protocol_www_trailing_slash_and_query():
    assert normalise_linkedin("https://www.linkedin.com/in/leewerrell/?foo=bar") == "linkedin.com/in/leewerrell"

def test_lowercases():
    assert normalise_linkedin("HTTPS://WWW.LinkedIn.com/in/AmyHall") == "linkedin.com/in/amyhall"

def test_handles_http():
    assert normalise_linkedin("http://linkedin.com/in/x") == "linkedin.com/in/x"

def test_handles_no_trailing_slash():
    assert normalise_linkedin("linkedin.com/in/x") == "linkedin.com/in/x"

def test_strips_fragment():
    assert normalise_linkedin("https://linkedin.com/in/x#about") == "linkedin.com/in/x"
