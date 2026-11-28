"""Reproduce data feasibility audit; does not train models."""
from pathlib import Path
import hashlib
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

def build_samples(raw):
    d = raw.copy()
    d['LastUpdated'] = pd.to_datetime(d['LastUpdated'], errors='raise')
    d = d.drop_duplicates()
    assert not d.duplicated(['SystemCodeNumber','LastUpdated']).any(), 'Conflicting timestamps: review before modeling'
    d = d[(d.Occupancy >= 0) & (d.Occupancy <= d.Capacity) & (d.Capacity > 0)].copy()
    assert d.groupby('SystemCodeNumber').Capacity.nunique().max() == 1, 'Capacity changes: review protocol'
    d['date'] = d.LastUpdated.dt.normalize()
    rows = []
    for (k, day), g in d.groupby(['SystemCodeNumber','date']):
        grid = pd.DataFrame({'issue_time': pd.date_range(day + pd.Timedelta(hours=8,minutes=5), day + pd.Timedelta(hours=16,minutes=35), freq='30min')})
        a = pd.merge_asof(grid, g[['LastUpdated','Capacity','Occupancy']].sort_values('LastUpdated'), left_on='issue_time', right_on='LastUpdated', direction='backward', tolerance=pd.Timedelta(minutes=15))
        a['parking_id'] = k
        a['date'] = day
        a['prev_occupancy'] = a.Occupancy.shift(1)
        a['prev_observed_at'] = a.LastUpdated.shift(1)
        a['target_occupancy'] = a.Occupancy.shift(-1)
        a['target_observed_at'] = a.LastUpdated.shift(-1)
        a['target_time'] = a.issue_time + pd.Timedelta(minutes=30)
        rows.append(a)
    a = pd.concat(rows, ignore_index=True).dropna(subset=['Occupancy','prev_occupancy','target_occupancy']).copy()
    a['split'] = 'test'
    a.loc[a.target_time < pd.Timestamp('2016-12-06'),'split'] = 'validation'
    a.loc[a.target_time < pd.Timestamp('2016-11-25'),'split'] = 'train'
    train = a[a.split == 'train']
    eligible = train.groupby('parking_id').agg(n=('issue_time','size'), days=('date','nunique')).query('n >= 100 and days >= 10').index
    a = a[a.parking_id.isin(eligible)].copy()
    assert (a.LastUpdated <= a.issue_time).all()
    assert (a.prev_observed_at <= a.issue_time - pd.Timedelta(minutes=30)).all()
    assert (a.target_observed_at > a.issue_time).all()
    assert (a.target_observed_at <= a.target_time).all()
    assert (a.target_time - a.issue_time == pd.Timedelta(minutes=30)).all()
    assert (a.target_time.dt.normalize() == a.date).all()
    assert not a.duplicated(['parking_id','issue_time']).any()
    for col, bound in [('LastUpdated',a.issue_time), ('prev_observed_at',a.issue_time-pd.Timedelta(minutes=30)), ('target_observed_at',a.target_time)]:
        assert ((bound-a[col]) <= pd.Timedelta(minutes=15)).all()
    return d, a.sort_values(['issue_time','parking_id']).reset_index(drop=True), sorted(set(d.SystemCodeNumber)-set(eligible))

def main():
    path = ROOT/'data/dataset.csv'
    raw = pd.read_csv(path)
    d, a, excluded = build_samples(raw)
    dedup = raw.drop_duplicates()
    result = {'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(), 'raw_rows':len(raw), 'raw_ids':raw.SystemCodeNumber.nunique(), 'missing_values':int(raw.isna().sum().sum()), 'duplicate_rows':int(raw.duplicated().sum()), 'negative_occupancy_after_dedup':int((dedup.Occupancy<0).sum()), 'above_capacity_after_dedup':int((dedup.Occupancy>dedup.Capacity).sum()), 'clean_rows':len(d), 'excluded_ids':excluded, 'eligible_ids':int(a.parking_id.nunique()), 'samples':len(a), 'splits':a.groupby('split').size().to_dict(), 'split_days':a.groupby('split').date.nunique().to_dict(), 'split_ids':a.groupby('split').parking_id.nunique().to_dict(), 'pandas_version':pd.__version__}
    out = ROOT/'outputs'; out.mkdir(exist_ok=True)
    (out/'data_audit.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    a.groupby(['parking_id','split']).size().unstack(fill_value=0).to_csv(out/'audit_counts_by_id.csv')
    print(json.dumps(result,indent=2))

if __name__ == '__main__':
    main()
