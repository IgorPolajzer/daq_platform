from enum import Enum


class FileType(Enum):
    WAV = "Wav"

    @staticmethod
    def determine_file_type(file_path):

        if file_path.endswith('.wav'):
            return FileType.WAV

        raise Exception("Invalid file type")