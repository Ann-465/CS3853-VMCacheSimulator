import math

# cache hit: 1 cycle
# cache miss: 4 cycles
# instuctions executation: 2 cycle per instruction
# effective address calculation: 1 cycle per instruction
# page fault: 100 cycles per page faults
def calculate_cpi(instructions, cycles):
    if instructions == 0:
        raise ValueError("Number of instructions must be greater than zero.")
    
    cpi = cycles / instructions
    return cpi

def calculate_misspenatly(block_size):
    num_reads = math.ceil(block_size / 4)
    miss_penalty = num_reads * 4
    return miss_penalty

def calculate_total_cycles(block_size, instructions, cache_misses, cache_hits, page_faults, data_accesses):
    total_cycles = cache_hits + cache_misses * calculate_misspenatly(block_size) + instructions * 2 + data_accesses + page_faults * 100
    return total_cycles

def calculate_total_misses(compulsory_misses, conflict_misses):
    total_misses = compulsory_misses + conflict_misses
    return total_misses

def calculate_total_cache_accesses(cache_hits, compulsory_misses, conflict_misses):
    total_accesses = cache_hits + compulsory_misses + conflict_misses
    return total_accesses

def calculate_hit_rate(cache_hits, total_accesses):
    if total_accesses == 0:
        raise ValueError("Total accesses must be greater than zero.")
    
    hit_rate = (cache_hits * 100) / total_accesses
    return hit_rate

def calculate_miss_rate(hit_rate):
    miss_rate = 100 - hit_rate
    return miss_rate

def calculate_unused_blocks(total_blocks, compulsory_misses):
    unused_blocks = total_blocks - compulsory_misses
    return unused_blocks

def calculate_unused_kb(block_size, total_block, compulsory_misses, overhead_size):
    unused_kb = ((total_block - compulsory_misses) * (block_size + overhead_size)) / 1024
    return unused_kb

def calculate_wasted_cost(unused_kb):
    wasted_cost = unused_kb * 0.07
    return wasted_cost

def calculate_waste_percentage(unused_kb, implement_mem_size):
    if implement_mem_size == 0:
        raise ValueError("Implemented memory size must be greater than zero.")
    
    waste_percentage = (unused_kb / implement_mem_size) * 100
    return waste_percentage