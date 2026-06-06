import asyncio
import io
import json
import logging
import random
from dataclasses import dataclass
from typing import Optional, Union

import aiohttp
import requests

ErrorCodes = {
    102: "No such method",
    103: "Not enough data",
    104: "Wrong data",
    105: "Something went wrong",
    106: "Requests are too frequent",
    120: "Your company is disabled",
    121: "Your key or secret is wrong",
    150: "Can't call to the ext",
    151: "Can't call to the external number",
}


class Call:
    def __init__(self, binotel: "Binotel", generalCallID, **kwargs):
        self.generalCallID = generalCallID
        self.data = kwargs
        self.binotel = binotel
        self.external_number = None

    async def get_recording(self):
        response = await self.binotel.get_recording(self)
        return Recording(**response)

    @property
    async def recording(self):
        recording = await self.get_recording()
        return recording

    async def download_recording(self, recording=None, destination=None):
        if not recording:
            recording = await self.recording
        try:
            return await recording.download_file(destination)
        except Exception as e:
            # logging.error(e)
            if "Not Loaded" == str(e):
                await asyncio.sleep(10)
                return await self.download_recording(destination)


@dataclass
class Recording:
    status: str
    url: str

    async def download_file(self,
                            destination: Optional[str] = None,
                            chunk_size: Optional[int] = 65536,
                            seek: Optional[bool] = True):
        """
        :param destination: filename or instance of :class:`io.IOBase`. For e. g. :class:`io.BytesIO`
        :param chunk_size: Integer
        :param seek: Boolean - go to start of file when downloading is finished.
        :return: destination
        """
        if destination is None:
            destination = io.BytesIO()

        dest = destination if isinstance(destination, io.IOBase) else open(destination, 'wb')
        async with aiohttp.ClientSession() as session:
            async with session.get(self.url) as response:

                while True:
                    chunk = await response.content.read(chunk_size)
                    if not chunk:
                        break
                    if "Error" in str(chunk):
                        raise Exception("Not Loaded")
                    dest.write(chunk)
                    dest.flush()
            if seek:
                dest.seek(0)
            return dest


class Binotel(object):
    URL = "https://api.binotel.com/api/4.0"

    def __init__(self, key, secret):
        self.key = key
        self.secret = secret

    def _prepare_data(self, **kwargs):
        return json.dumps(kwargs)

    async def _get(self, part):
        url = f"{self.URL}/{part}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, verify_ssl=False) as resp:
                return await resp.json()

    def _sync_get(self, part):
        url = f"{self.URL}/{part}"

        return requests.get(url, verify=False).json()

    async def _post(self, part, **data):
        url = f"{self.URL}/{part}"

        data = self._prepare_data(**data,
                                  key=self.key,
                                  secret=self.secret)

        async with aiohttp.ClientSession() as session:
            # logging.info(f"Try {url=} with {data=}")
            async with session.post(url, verify_ssl=False, data=data) as response:
                response = await response.json()
                if response.get('status') == 'success':
                    return response
                code, message = response.get('code'), response.get('message')
                error = ErrorCodes[int(code)]
                raise Exception(f"Error: {code} = {error}")

    async def call_with_announcement(self, external_number: str, voice_file_id: str):
        """
        :param external_number: Required - Телефонный номер
        :param voice_file_id: Required - Идентификатор голосового файла (список голосовых файлов)
        """
        path = "calls/call-with-announcement.json"

        response = await self._post(path,
                                    externalNumber=external_number,
                                    voiceFileID=voice_file_id)
        return Call(binotel=self, external_number=external_number, **response)

    async def hangup_call(self, call: Call):
        return await self._post("calls/hangup-call.json", generalCallID=call.generalCallID)

    async def get_recording(self, call: Call, count=0):
        try:
            return await self._post("stats/call-record.json", generalCallID=call.generalCallID)
        except Exception as e:
            if str(e) == "Error: 104 = Wrong data":
                # logging.error(f"Error. No answer for call {call.external_number}")
                if count == 10:
                    raise Exception("No call")
                await asyncio.sleep(20)
                return await self.get_recording(call, count=count + 1)

    async def get_list_of_voice_files(self):
        return await self._post("settings/list-of-voice-files.json")


#
#
# async def main():
#     import json
#     binotel = Binotel(
#         key="--",
#         secret="--"
#     )
#
#     # lv = (await binotel.get_list_of_voice_files()).get("listOfVoiceFiles")
#     # print(json.dumps(lv, ensure_ascii=False))
# # #
#     call = await binotel.call_with_announcement(
#         external_number="0500764312",
#         voice_file_id="233119")
#     # await asyncio.sleep(10)
#     # recording = await call.download_recording()
#     # print(recording)
# #
# #
# asyncio.run(main())
