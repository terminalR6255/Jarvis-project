
#BEFORE YOU RUN THIS CODE, MAKE SURE YOU ALREADY READ THE README.md FILE, AND FOLLOW THE INSTRUCTIONS IN IT.


"""

import os
import signal
import queue
import threading

from dotenv import load_dotenv
from elevenlabs.client import ElevenLabs
from elevenlabs.conversational_ai.conversation import Conversation
from elevenlabs.conversational_ai.default_audio_interface import DefaultAudioInterface

load_dotenv()

agent_id = os.getenv("AGENT_ID")
api_key = os.getenv("ELEVENLABS_API_KEY")


class CustomAudioInterface(DefaultAudioInterface):

    def _start(self, input_callback):
        self.input_callback = input_callback

        self.output_queue = queue.Queue()
        self.should_stop = threading.Event()
        self.output_thread = threading.Thread(target=self._output_thread)

        should_stop = self.should_stop

        def in_callback(in_data, frame_count, time_info, status):
            if not should_stop.is_set():
                input_callback(in_data)
            return (None, self.pyaudio.paContinue)

        self.p = self.pyaudio.PyAudio()

        self.in_stream = self.p.open(
            format=self.pyaudio.paInt16,
            channels=1,
            rate=16000,
            input=True,
            input_device_index=20,
            stream_callback=in_callback,
            frames_per_buffer=self.INPUT_FRAMES_PER_BUFFER,
            start=True,
        )

        self.out_stream = self.p.open(
            format=self.pyaudio.paInt16,
            channels=1,
            rate=16000,
            output=True,
            output_device_index=19,
            frames_per_buffer=self.OUTPUT_FRAMES_PER_BUFFER,
            start=True,
        )

        self.output_thread.start()
        self._running = True


client = ElevenLabs(api_key=api_key)

conversation = Conversation(
    client,
    agent_id,
    requires_auth=bool(api_key),
    audio_interface=CustomAudioInterface(),
    callback_agent_response=lambda response: print(f"Agent: {response}"),
    callback_agent_response_correction=lambda original, corrected: print(
        f"Agent: {original} -> {corrected}"
    ),
    callback_user_transcript=lambda transcript: print(f"User: {transcript}"),
)

conversation.start_session()

signal.signal(
    signal.SIGINT,
    lambda sig, frame: conversation.end_session()
)

conversation_id = conversation.wait_for_session_end()
print(f"Conversation ID: {conversation_id}")

"""
