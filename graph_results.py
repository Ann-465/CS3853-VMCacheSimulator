import argparse
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description='Graph cache simulation results')
parser.add_argument('--csv', type=Path, default=ROOT/'simulation_results'/'simulation_results.csv')
parser.add_argument('--output', type=Path, default=ROOT/'graphs_combined')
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
        ('block_size_bytes','cpi','Block size (bytes)','CPI (cycles/instruction)','block_size_vs_cpi',[8,16,64]),
        ('associativity','conflict_misses','Associativity (ways)','Conflict misses','associativity_vs_conflict_misses',[1,2,4,8,16]),
        ('replacement_policy','cpi','Replacement policy','CPI (cycles/instruction)','replacement_policy_vs_cpi',['RR','RND']),
        ('cache_size_kb','unused_cache_kb','Cache size (KB)','Unused cache space (KB)','cache_size_vs_unused_space',[8,64,256,1024]),
    ]
    count = 0
    args.output.mkdir(parents=True, exist_ok=True)
    traces = sorted(df['trace_file'].dropna().unique())
    labels = {'cache_size_kb':'Cache','block_size_bytes':'Block','associativity':'Ways','replacement_policy':'Policy'}
    units = {'cache_size_kb':' KB','block_size_bytes':' B'}
    for x,y,xlabel,ylabel,name,order in specs:
        controls = {k:v for k,v in fixed.items() if k != x}
        subset = good.copy()
        for k,v in controls.items():
            subset = subset[subset[k].eq(v)]
        fig, ax = plt.subplots(figsize=(11,6))
        positions = list(range(len(order)))
        width = 0.8 / max(len(traces), 1)
        plotted = 0
        for i, trace in enumerate(traces):
            values = subset[subset['trace_file'].eq(trace)].groupby(x)[y].mean().reindex(order)
            if values.isna().any():
                print(f'WARNING {trace}: {name} missing {values.index[values.isna()].tolist()}')
            if not values.notna().any():
                continue
            if x in ('replacement_policy','block_size_bytes'):
                offsets = [p + (i-(len(traces)-1)/2)*width for p in positions]
                ax.bar(offsets, values, width=width, label=trace)
            else:
                ax.plot(positions, values, marker=['o','s','^','D','v'][i%5], label=trace)
            plotted += 1
        if not plotted:
            print(f'SKIP {name}: no matching successful results')
            plt.close(fig)
            continue
        ax.set_xticks(positions, [str(v) for v in order])
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        subtitle = ' | '.join(f'{labels[k]}: {v}{units.get(k, "")}' for k,v in controls.items())
        ax.set_title(f'{xlabel} vs. {ylabel}\n{subtitle}', fontsize=12)
        ax.legend(fontsize=9, loc='best')
        ax.grid(axis='y', alpha=.25)
        ax.set_axisbelow(True)
        fig.tight_layout()
        fig.savefig(args.output/f'{name}.png', dpi=200)
        plt.close(fig)
        count += 1
    print(f'Saved {count} graphs to {args.output}')

if __name__ == '__main__':
    main()
