import pandas as pd, numpy as np
df=pd.read_csv('orders.csv',parse_dates=['created','cust_created']); it=pd.read_csv('order_items.csv')
new=pd.read_csv('products.csv'); old=pd.read_csv('products_nov.csv')
cat=pd.concat([new.assign(src='dec'),old.assign(src='nov')]).copy()
cat['rank']=cat.status.map({'sale':0,'out':1,'hidden':2}).fillna(3)
cat=cat.sort_values(['rank','src']).drop_duplicates('name')
def fam(n,c):
    c=str(c)
    if 'مطبخ' in c or 'محمر' in n or 'مفطح' in n or 'مكشن' in n or 'مضغوط' in n or 'مدخن' in n: return 'مطبخ حلالنا'
    if n.startswith('الباقة'): return 'خدمات/إضافات'
    if 'ذبائح كاملة' in c or 'ذبيحة كاملة' in n or 'كيلو' in n and ('نعيمي بلدي (' in n or 'حري بلدي (' in n or 'مرابي' in n or 'التيس' in n) or n in ('نصف حاشي محلي','حاشي كامل','ربع حاشي محلي','حاشي محلي'): return 'ذبائح كاملة'
    if 'بوكس' in n: return 'بوكسات'
    if 'نصف خروف' in n: return 'نصف خروف جذع'
    return 'قطعيات ومفروم'
def species(n):
    if 'عجل' in n: return 'عجل'
    if 'حاشي' in n: return 'حاشي'
    if 'نعيمي' in n or 'نجدي' in n: return 'نعيمي'
    if 'حري' in n: return 'حري'
    if any(k in n for k in ['سواكني','رفيدي','بربري','تيس','التيس']): return 'مرابي/أخرى'
    return 'مختلط/أخرى'
cat['family']=[fam(n,c) for n,c in zip(cat.name,cat.cats)]
it=it.merge(cat[['name','price','cost','family','status','src']].rename(columns={'status':'cat_status'}),on='name',how='left')
it['family']=it.family.fillna('غير مطابق'); it['species']=it.name.map(species)
it['est_value']=it.qty*it.price
NONQ={'canceled','deleted','payment_pending','request_quote','restored'}
df['day']=df.created.dt.normalize(); df['qualified']=(~df.status.isin(NONQ))&(df.total>0)
df['month']=np.where(df.day>='2026-12-01','ديسمبر 1–7','نوفمبر')
df['period']=np.select([df.day>='2026-12-04',df.day>='2026-12-01'],['4–7 ديسمبر (بعد تغيير الكتالوج)','1–3 ديسمبر'],'نوفمبر')
ag=it.groupby(['order_id','family']).est_value.sum().unstack(fill_value=0)
df=df.merge(ag.idxmax(axis=1).rename('primary_family'),left_on='order_id',right_index=True,how='left')
sp=it.groupby('order_id').species.apply(lambda s:'|'.join(sorted(set(s))))
df=df.merge(sp.rename('species_set'),left_on='order_id',right_index=True,how='left')
nm=it.groupby('order_id').apply(lambda g:' + '.join(f"{q}×{n}" for n,q in zip(g['name'],g['qty'])))
df=df.merge(nm.rename('items_text'),left_on='order_id',right_index=True,how='left')
df['band']=pd.cut(df.total,[-1,400,600,800,850,1000,1e9],right=False,labels=['<400','400–599','600–799','800–849','850–999','1000+'])
df['gap_to_850']=(850-df.total).clip(lower=0)
df.to_pickle('orders2.pkl'); it.to_csv('items2.csv',index=False)
print(it.family.value_counts()); print('unmatched',it[it.price.isna()].name.unique())
