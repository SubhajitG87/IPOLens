
import argparse
import csv
import json
from tabulate import tabulate
from ipolens.data_fetcher.calendar import get_ipos
from ipolens.analysis.recommender import analyze_ipos
from ipolens.analysis.analytics import summarize_ipos

def run_cli(argv=None):
    parser = argparse.ArgumentParser(prog='ipolens', description='IPO Lens CLI')
    parser.add_argument('--source', choices=['all','nse','bse','chittorgarh'], default='all')
    parser.add_argument('--fetch', action='store_true', help='Fetch IPOs (live)')
    parser.add_argument('--export', choices=['csv','json'], help='Export results to file')
    parser.add_argument('--summary', action='store_true', help='Show analytics summary')
    args = parser.parse_args(argv)
    ipos = get_ipos(source=args.source)
    ipos = analyze_ipos(ipos)
    rows = []
    for ipo in ipos:
        rows.append([ipo.name, ipo.exchange, ipo.open_date, ipo.close_date, ipo.price_band, ipo.recommendation])
    print('\nIPO Lens - Results\n')
    print(tabulate(rows, headers=['Company','Exchange','Open','Close','Price band','Verdict']))
    if args.summary:
        print('\nSummary:')
        print(json.dumps(summarize_ipos(ipos), indent=2))
    if args.export:
        path = f'ipolens_export.{args.export}'
        if args.export == 'json':
            with open(path,'w',encoding='utf-8') as f:
                json.dump([ipo.dict() for ipo in ipos], f, indent=2)
        else:
            with open(path,'w',newline='',encoding='utf-8') as f:
                w = csv.writer(f)
                w.writerow(['company','exchange','open','close','price_band','verdict'])
                for ipo in ipos:
                    w.writerow([ipo.name, ipo.exchange, ipo.open_date, ipo.close_date, ipo.price_band, ipo.recommendation])
        print(f'Exported to {path}')

if __name__ == '__main__':
    run_cli()
