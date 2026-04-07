from Server import Server

class ServerInventory:

    def __init__(self):
        self.head: Server | None = None
        self.tail: Server | None = None
        self.length: int = 0


    def _traverse_to_index(self, index: int) -> Server:

        if index < 0 or index >= self.length:
            raise IndexError(f"Index {index} is out of range (length={self.length}).")

        if index <= self.length // 2:
            current = self.head
            for _ in range(index):
                current = current.next
        else:
            current = self.tail
            for _ in range(self.length - 1, index, -1):
                current = current.prev

        return current


    def append(self, name: str, ip: str, active: bool = True) -> Server:
        
        new_node = Server(name, ip, active)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            new_node.prev = self.tail
            self.tail.next = new_node
            self.tail = new_node
        self.length += 1
        return new_node
    

    def prepend(self, name: str, ip: str, active: bool = True) -> Server:
        
        new_node = Server(name, ip, active)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            new_node.next = self.head
            self.head.prev = new_node
            self.head = new_node
        self.length += 1
        return new_node
    

    def insert(self, index: int, name: str, ip: str, active: bool = True) -> Server:

        if index <= 0:
            return self.prepend(name, ip, active)
        if index >= self.length:
            return self.append(name, ip, active)

        new_node = Server(name, ip, active)
        leader = self._traverse_to_index(index - 1)
        follower = leader.next

        leader.next = new_node
        new_node.prev = leader
        new_node.next = follower
        follower.prev = new_node
        self.length += 1
        return new_node
    

    def remove(self, index: int) -> Server:
        
        if self.length == 0:
            raise IndexError("Cannot remove from an empty inventory.")

        node = self._traverse_to_index(index)

        if index == 0:
            self.head = self.head.next
            if self.head:
                self.head.prev = None
            else:
                self.tail = None
        elif index == self.length - 1:
            self.tail = self.tail.prev
            if self.tail:
                self.tail.next = None
            else:
                self.head = None
        else:
            leader = node.prev
            follower = node.next
            leader.next = follower
            follower.prev = leader

        node.next = None
        node.prev = None
        self.length -= 1
        return node
    
    def print_list(self) -> None:
        
        current = self.head
        parts = []
        while current:
            status = "ON" if current.active else "OFF"
            parts.append(f"[{current.name} | {current.ip} | {status}]")
            current = current.next
        print(" <-> ".join(parts) if parts else "(empty)")