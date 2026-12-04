import argparse
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description='Graph cache simulation results')
parser.add_argument('--csv', type=Path, default=ROOT/'simulation_results'/'simulation_results.csv')
parser.add_argument('--output', type=Path, default=ROOT/'graphs')
parser.add_argument('--cache', type=int, default=256)
parser.add_argument('--block', type=int, default=16)
parser.add_argument('--ways', type=int, default=4)
parser.add_argument('--policy', choices=['RR','RND'], default='RR')
args = parser.parse_args()

def main():
    df = pd.read_csv(args.csv)
    df['replacement_policy'] = df['replacement_policy'].str.upper()
    metrics = ['hit_rate_percent','cpi','conflict_misses','unused_cache_kb']
    for col in metrics + ['cache_size_kb','block_size_bytes','associativity']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    good = df[df['status'].str.upper().eq('OK')].copy()
    print(f'{len(good)} successful rows; {len(df)-len(good)} excluded rows')
    fixed = dict(cache_size_kb=args.cache, block_size_bytes=args.block,
                 associativity=args.ways, replacement_policy=args.policy)
    specs = [
        ('cache_size_kb','hit_rate_percent','Cache size (KB)','Hit rate (%)','cache_size_vs_hit_rate',[8,64,256,1024]),
        ('block_size_bytes','cpi','Block size (bytes)','CPI (cycles/instruction)','block_size_vs_cpi',[4,16,64]),
        ('associativity','conflict_misses','Associativity (ways)','Conflict misses','associativity_vs_conflict_misses',[1,2,4,8,16]),
        ('replacement_policy','cpi','Replacement policy','CPI (cycles/instruction)','replacement_policy_vs_cpi',['RR','RND']),
        ('cache_size_kb','unused_cache_kb','Cache size (KB)','Unused cache space (KB)','cache_size_vs_unused_space',[8,64,256,1024]),
    ]
    count = 0
    for trace in df['trace_file'].dropna().unique():
        folder = args.output / Path(trace).name
        folder.mkdir(parents=True, exist_ok=True)
        for x,y,xlabel,ylabel,name,order in specs:
            subset = good[good['trace_file'].eq(trace)]
            controls = {k:v for k,v in fixed.items() if k != x}
            for k,v in controls.items():
                subset = subset[subset[k].eq(v)]
            values = subset.groupby(x)[y].mean().reindex(order)
            if values.notna().sum() == 0:
                print(f'SKIP {trace}: {name} (no matching successful results)')
                continue
            if values.isna().any():
                print(f'WARNING {trace}: {name} missing {values.index[values.isna()].tolist()}')
            fig, ax = plt.subplots(figsize=(8,5))
            positions = list(range(len(order)))
            if x in ('replacement_policy','block_size_bytes'):
                ax.bar(positions, values)
            else:
                ax.plot(positions, values, marker='o')
            ax.set_xticks(positions, [str(v) for v in order])
            ax.set_xlabel(xlabel)
            ax.set_ylabel(ylabel)
            labels = {'cache_size_kb':'Cache','block_size_bytes':'Block','associativity':'Ways','replacement_policy':'Policy'}
            units = {'cache_size_kb':' KB','block_size_bytes':' B'}
            subtitle = ' | '.join(f'{labels[k]}: {v}{units.get(k, "")}' for k,v in controls.items())
            ax.set_title(f'{xlabel} vs. {ylabel}\n{trace}\n{subtitle}', fontsize=11)
            ax.grid(axis='y', alpha=.25)
            ax.set_axisbelow(True)
            fig.tight_layout()
            fig.savefig(folder/f'{name}.png', dpi=200)
            plt.close(fig)
            count += 1
    print(f'Saved {count} graphs to {args.output}')

if __name__ == '__main__':
    main()
