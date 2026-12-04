import random


class Cache:
    #Set-associative cache metadata and physical-address mapping.

    def __init__(self, cache_size_kb, block_size, associativity,
                 replacement_policy="RR"):

        cache_size_bytes = cache_size_kb * 1024
        self.num_blocks = cache_size_bytes // block_size
        self.num_sets = self.num_blocks // associativity
        policy = replacement_policy.upper()
        self.block_size = block_size
        self.associativity = associativity
        self.replacement_policy = policy

        # Each way stores its tag, or None when the line is invalid.
        self.sets = [[None] * associativity for _ in range(self.num_sets)]
        self.next_victim = [0] * self.num_sets
        self.hits = 0
        self.misses = 0

        self.compulsory_misses = 0
        self.conflict_misses = 0

    def map_address(self, physical_address):
        #Return the block number, set index, tag, and byte offset.

        block_number, block_offset = divmod(physical_address, self.block_size)
        set_index = block_number % self.num_sets
        tag = block_number // self.num_sets

        return {
            "block_number": block_number,
            "set_index": set_index,
            "tag": tag,
            "block_offset": block_offset,
        }

    def access(self, physical_address):
        #Access an address; return True on hit and False on miss.
        address = self.map_address(physical_address)
        cache_set = self.sets[address["set_index"]]
        tag = address["tag"]

        if tag in cache_set:
            self.hits += 1
            return True

        self.misses += 1

        try:
            invalid_way = cache_set.index(None)
            self.compulsory_misses += 1
            cache_set[invalid_way] = tag
        except ValueError:
            self.conflict_misses += 1
            
            if self.replacement_policy == "RR":
                victim_way = self.next_victim[address["set_index"]]
                self.next_victim[address["set_index"]] = (
                    victim_way + 1
                ) % self.associativity
            else:
                victim_way = random.randrange(self.associativity)

            cache_set[victim_way] = tag

        return False

    def invalidate_page(self, physical_page):
        # Remove cached blocks belonging to this physical page.
        page_start = physical_page * 4096
        page_end = page_start + 4096

        for set_index, cache_set in enumerate(self.sets):
            for way, tag in enumerate(cache_set):
                if tag is None:
                    continue

                block_number = tag * self.num_sets + set_index
                block_address = block_number * self.block_size

                if page_start <= block_address < page_end:
                    cache_set[way] = None

    