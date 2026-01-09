from typing import Union


class SFB:
    """Class for reading and writing PS3 .SFB (disc metadata) files."""

    def __init__(self):
        self._sfb = b"\x00" * 4
        self.version = b"\x00" * 4
        self.un1 = b"\x00" * 0x18
        self.hybrid_flag = b"\x00" * 0x10
        self.dcdo = b"\x00" * 4  # Disc Content Data Offset
        self.dcdl = b"\x00" * 4  # Disc Content Data Length
        self.un2 = b"\x00" * 8
        self.title_id = b"\x00" * 0x10
        self.dtdo = b"\x00" * 4  # Disc Title Data Offset
        self.dtdl = b"\x00" * 4  # Disc Title Data Length
        self.un3 = b"\x00" * 0x1A8
        self.flags = b"\x00" * 0x20  # Disc Content
        self.title = b"\x00" * 0x10  # Disc Title
        self.un4 = b"\x00" * 0x3D0

    @staticmethod
    def load(fp: Union[str, bytes]):
        """Load SFB file from disk."""
        result = SFB()

        if isinstance(fp, bytes):
            # This is probably a little in-efficient, but I'd much rather use this instead of repeating myself
            from io import BytesIO

            f = BytesIO(fp)
        else:
            f = open(fp, "rb")

        with f:
            result._sfb = f.read(4)
            result.version = f.read(4)
            result.un1 = f.read(0x18)
            result.hybrid_flag = f.read(0x10)
            result.dcdo = f.read(4)
            result.dcdl = f.read(4)
            result.un2 = f.read(8)
            result.title_id = f.read(0x10)
            result.dtdo = f.read(4)
            result.dtdl = f.read(4)
            result.un3 = f.read(0x1A8)
            result.flags = f.read(0x20)
            result.title = f.read(0x10)
            result.un4 = f.read(0x3D0)

        return result

    def write(self, file_path):
        """Write SFB file to disk."""
        with open(file_path, "wb") as f:
            f.write(self._sfb)
            f.write(self.version)
            f.write(self.un1)
            f.write(self.hybrid_flag)
            f.write(self.dcdo)
            f.write(self.dcdl)
            f.write(self.un2)
            f.write(self.title_id)
            f.write(self.dtdo)
            f.write(self.dtdl)
            f.write(self.un3)
            f.write(self.flags)
            f.write(self.title)
            f.write(self.un4)

    def get_string(self, byte_data):
        """Convert bytes to string, stopping at null terminator."""
        try:
            null_index = byte_data.index(b"\x00")
            return byte_data[:null_index].decode("ascii", errors="ignore")
        except (ValueError, UnicodeDecodeError):
            return byte_data.decode("ascii", errors="ignore")

    def set_string(self, value, max_length):
        """Convert string to fixed-length byte array."""
        byte_value = value.encode("ascii")[:max_length]
        return byte_value.ljust(max_length, b"\x00")

    def get_hex_string(self, byte_data):
        """Convert bytes to hex string without leading zeros."""
        return byte_data.hex().lstrip("0") or "0"

    def print_info(self):
        """Print all SFB information."""
        print(f"[*] .SFB: {self.get_string(self._sfb)}")
        print(f"[*] Version: {self.get_hex_string(self.version)}")
        print(f"[*] HYBRID_FLAG: {self.get_string(self.hybrid_flag)}")
        print(f"[*] Disc Content Data Offset: {self.get_hex_string(self.dcdo)}")
        print(f"[*] Disc Content Data Length: {self.get_hex_string(self.dcdl)}")
        print(f"[*] TITLE_ID: {self.get_string(self.title_id)}")
        print(f"[*] Disc Title Data Offset: {self.get_hex_string(self.dtdo)}")
        print(f"[*] Disc Title Data Length: {self.get_hex_string(self.dtdl)}")
        print(f"[*] Disc Content: {self.get_string(self.flags)}")
        print(f"[*] Disc Title: {self.get_string(self.title)}")


if __name__ == "__main__":
    f = SFB.load("./tests/PS3_DISC.SFB")
    f.print_info()
