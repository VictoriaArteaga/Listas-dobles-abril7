class Server:

    def __init__(self, name: str, ip: str, active: bool = True): 
        self.name: str = name
        self.ip: str = ip
        self.active: bool = active
        self.next: "Server | None" = None
        self.prev: "Server | None" = None