from fastapi.responses import Response

# Minimal TwiML helpers
TWIML_XML_HEADER = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>"

def say_twiml(text: str, lang: str = "en-GB") -> Response:
    xml = f"""
{TWIML_XML_HEADER}
<Response>
  <Say language="{lang}">{text}</Say>
</Response>
""".strip()
    return Response(content=xml, media_type="application/xml")

def play_twiml(url: str) -> Response:
    xml = f"""
{TWIML_XML_HEADER}
<Response>
  <Play>{url}</Play>
</Response>
""".strip()
    return Response(content=xml, media_type="application/xml")

def hangup_twiml() -> Response:
    xml = f"""
{TWIML_XML_HEADER}
<Response>
  <Hangup/>
</Response>
""".strip()
    return Response(content=xml, media_type="application/xml")

def record_and_post_to(
    action_url: str,
    prompt_text: str,
    lang: str = "en-GB",
    max_length: int = 20,
    play_beep: bool = True,
) -> Response:
    """
    Return TwiML that plays a prompt, then records the caller and POSTs the result
    (with RecordingUrl) to `action_url`.

    NOTE: Twilio requires an ABSOLUTE, publicly reachable URL in production
    (e.g., your ngrok tunnel). If `action_url` is relative here, Twilio will not
    be able to call it unless your proxy expands it.
    """
    play_beep_str = "true" if play_beep else "false"
    xml = f"""
{TWIML_XML_HEADER}
<Response>
  <Say language="{lang}">{prompt_text}</Say>
  <Record action="{action_url}" method="POST"
          maxLength="{max_length}" playBeep="{play_beep_str}" trim="trim-silence" />
</Response>
""".strip()
    return Response(content=xml, media_type="application/xml")

# TO TEST:
#python - <<'PY'
#from app.telephony import say_twiml, play_twiml, hangup_twiml
#print(say_twiml("Hello, this is a test").body)
#PY