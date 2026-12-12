"""Exercise the original banked decoder in py65."""


def trace(entries, banks, protected_ranges=()):
    from py65.devices.mpu6502 import MPU

    # Distinct expansion-bank values from the player's first detection table.
    values = (0x81, 0x83, 0x85, 0x87, 0x89, 0x8b, 0x8d,
              0x8f, 0xa1, 0xa3, 0xa5, 0xa7, 0xa9, 0xab)
    if len(banks) != len(values):
        raise ValueError('trace expects fourteen v035 staging banks')

    class Memory:
        def __init__(self):
            self.ram = [0] * 65536
            self.bank = 0
            self.reads = [set() for _ in banks]

        def __getitem__(self, address):
            if isinstance(address, slice):
                return self.ram[address]
            if any(lo <= address < hi for lo, hi in protected_ranges):
                raise ValueError(f'music reads video RAM at ${address:04X}')
            if 0x4000 <= address < 0x8000:
                offset = address - 0x4000
                self.reads[self.bank].add(offset)
                return banks[self.bank][offset]
            return self.ram[address]

        def __setitem__(self, address, value):
            if any(lo <= address < hi for lo, hi in protected_ranges):
                raise ValueError(f'music writes video RAM at ${address:04X}')
            self.ram[address] = value
            if address == 0xd301:
                self.bank = values.index(value)

    memory = Memory()
    for start, end, payload in entries:
        if (start, end) != (0x8000, 0xbfff):
            memory.ram[start:end + 1] = payload
    for address, expected in ((0x2210, bytes.fromhex('48 8a 48 98 48')),
                              (0x2351, bytes.fromhex('a0 00 b1 a0')),
                              (0x3180, bytes.fromhex('a9 00 8d c8 24'))):
        if bytes(memory.ram[address:address + len(expected)]) != expected:
            raise ValueError(f'unexpected v035 routine at ${address:04X}')
    memory.ram[0x26fc:0x270a] = values
    cpu = MPU(memory=memory)

    def run_until(return_address):
        for _ in range(10000):
            if cpu.pc == return_address:
                return
            cpu.step()
        raise ValueError(f'player did not return: PC=${cpu.pc:04X}')

    def call(address):
        cpu.pc, cpu.sp = address, 0xfd
        memory.ram[0x1fe:0x200] = [0xfe, 0x7f]
        run_until(0x7fff)

    call(0x232d)  # real v035 restart/clock initialization
    call(0x237d)  # prime first register packet, as RUN does
    for tick in range(70000):
        if memory.ram[0x24c8]:
            break
        # NMI return stack: saved P, low PC, high PC. Execute the real handler.
        cpu.sp = 0xfa
        memory.ram[0x1fb:0x1fe] = [0x20, 0, 7]
        cpu.pc = 0x2210
        run_until(0x0700)
    else:
        raise ValueError('no end marker within 70,000 music updates')
    return tick, memory.reads
