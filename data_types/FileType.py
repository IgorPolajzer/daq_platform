from enum import Enum


class FileType(Enum):
    WAV = "Wav"
    MP3 = "Mp3"


    @staticmethod
    def determine_file_type(file_path):

        if file_path.endswith('.wav'):
            return FileType.WAV
        elif file_path.endswith('.mp3'):
            return FileType.MP3

        raise Exception("Invalid file type")