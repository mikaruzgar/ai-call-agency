from twilio.twiml.voice_response import Gather, VoiceResponse

from app.schemas import ClientConfig


def twiml_gather(
    config: ClientConfig,
    say_text: str,
    gather_action: str,
    reprompt: bool = False,
) -> str:
    """
    Build a TwiML response that speaks `say_text` and opens a <Gather>
    for the caller's next speech input.
    """
    response = VoiceResponse()

    gather = Gather(
        input="speech",
        action=gather_action,
        method="POST",
        language=config.stt_language,
        speech_timeout="auto",
        action_on_empty_result=True,
    )
    gather.say(say_text, voice=config.voice, language=config.language)
    response.append(gather)

    if reprompt:
        response.say(
            config.retry_message,
            voice=config.voice,
            language=config.language,
        )
        response.hangup()

    return str(response)


def twiml_say_and_hangup(config: ClientConfig, text: str) -> str:
    """Speak a final message and hang up."""
    response = VoiceResponse()
    response.say(text, voice=config.voice, language=config.language)
    response.hangup()
    return str(response)


def twiml_transfer(config: ClientConfig, pre_transfer_text: str) -> str:
    """
    Speak a handoff message then dial the human agent number.
    Falls back to goodbye message if no handoff number configured.
    """
    response = VoiceResponse()
    response.say(pre_transfer_text, voice=config.voice, language=config.language)

    if config.handoff_number:
        response.dial(config.handoff_number)
    else:
        response.say(
            config.transfer_unavailable_message,
            voice=config.voice,
            language=config.language,
        )
        response.hangup()

    return str(response)


def twiml_greeting(config: ClientConfig, gather_action: str) -> str:
    """Initial greeting TwiML for a new inbound call."""
    return twiml_gather(
        config=config,
        say_text=config.greeting,
        gather_action=gather_action,
    )
