"""Generate the transfer figure from released aggregate scores."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, FormatStrFormatter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'study' / 'results'
INK = '#17364A'
TEAL = '#006F68'
RUST = '#A14213'
GRID = '#D5DEE4'
DETAIL = '#51646E'

# Both panels show the same six rules. Positions of labels are in data units.
ROWS = [
    ('penalty_0', 'Min. loss', 's', INK, (.053, .1478), (.078, .1765)),
    ('known_f000', 'July joint', 'o', INK, (.0372, .1768), (.0678, .2115)),
    ('joint_tv_05_f000', 'Joint TV', '^', INK, (.0437, .1931), (.056, .2066)),
    ('single_00_p00_f000', 'Singles', 'X', RUST, (.0598, .19), (.0678, .195)),
    ('pair_00_p00_f000', 'Pairs', 'D', TEAL, (.0362, .1647), (.0447, .1568)),
    ('pair_00_p05_f000', 'Pairs + prior TV', 'P', TEAL, (.0335, .1535), (.053, .1680)),
]


def main():
    with (OUT / 'dro_replay.csv').open() as f:
        scores = {(r['target'], r['rule']):r for r in csv.DictReader(f)}
    plt.rcParams.update({
        'font.size':8, 'font.family':'DejaVu Sans', 'pdf.fonttype':42,
        'axes.spines.top':False, 'axes.spines.right':False,
        'axes.linewidth':.6, 'axes.edgecolor':DETAIL, 'text.color':INK,
        'axes.labelcolor':INK, 'axes.titlecolor':INK,
        'xtick.color':INK, 'ytick.color':INK})
    fig, axes = plt.subplots(1,2,figsize=(6.47,2.83),sharex=True,sharey=True)
    fig.subplots_adjust(left=.108,right=.974,bottom=.21,top=.871,wspace=.115)
    for i, (ax, target, label, n) in enumerate(zip(
            axes, ['August','new_lots'], ['A   August','B   New lots in August'], [4300,1168])):
        ax.set_title(label, loc='left', fontsize=9.4, weight='bold',pad=8)
        ax.set_title(f'n = {n:,}', loc='right', fontsize=8.1, color=DETAIL,pad=8)
        ax.set(xlim=(.02,.09),ylim=(.140,.217),
               xticks=[.02,.03,.04,.05,.06,.07,.08,.09],yticks=[.14,.16,.18,.20])
        ax.tick_params(length=2.2, pad=3, labelsize=7.6)
        ax.grid(axis='y', color=GRID, lw=.5)
        ax.xaxis.set_major_formatter(PercentFormatter(1,decimals=0))
        ax.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))
        ax.set_axisbelow(True)
        reference = scores[target,'penalty_0']
        best = float(reference['J']) - float(reference['excess'])
        ax.axhline(best, color=DETAIL, linestyle=(0,(4,2)),lw=.8,zorder=1)
        for key, name, marker, colour, *locations in ROWS:
            r = scores[target,key]
            x,y = float(r['worst']),float(r['J'])
            tx,ty = locations[i]
            ax.plot(x,y,marker=marker,ms=5.8 if marker in ('X','P') else 5.1,
                    mec=colour,mew=.7,mfc=colour if marker not in ('o','^') else 'white',zorder=4)
            ax.annotate(name, xy=(x,y), xytext=(tx,ty), fontsize=7.5,
                        ha='left' if tx > x else 'right', va='center', color=colour,
                        arrowprops=dict(arrowstyle='-',lw=.56,shrinkA=1.5,shrinkB=3.0,
                                        color=colour),annotation_clip=False,zorder=3)
    axes[0].set_ylabel('Priced loss, $J$', labelpad=5)
    fig.text(.54,.048,'Largest new-error rate across references', ha='center',fontsize=8.6)
    (ROOT/'paper').mkdir(exist_ok=True)
    fig.savefig(ROOT/'paper'/'transfer.pdf', metadata={'CreationDate':None})
    plt.close(fig)


if __name__ == '__main__':
    main()
