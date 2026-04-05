"""Generate README chart images from the mock dataset (run locally)."""
import sys, warnings
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent.parent))
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.metrics import make_scorer, f1_score, roc_auc_score, accuracy_score
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

SEED = 42
np.random.seed(SEED)

IMG_DIR = Path(__file__).resolve().parent.parent / "docs" / "images"
IMG_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "mock_diabetes_data.csv")

RAW_FEATURES  = ['age', 'bmi', 'fasting_glucose', 'hba1c', 'family_history', 'hypertension']
ONTO_FEATURES = RAW_FEATURES + ['onto_high_risk_flag', 'onto_risk_score']
DISPLAY = {
    'age': 'Age', 'bmi': 'BMI', 'fasting_glucose': 'Glucose',
    'hba1c': 'HbA1c', 'family_history': 'Fam.History',
    'hypertension': 'Hypertension', 'onto_high_risk_flag': 'Onto Flag',
    'onto_risk_score': 'Onto Score', 'risk': 'Risk'
}

# ── 1. Correlation heatmap ────────────────────────────────────────────────────
cols   = ONTO_FEATURES + ['risk']
corr   = df[cols].corr()
labels = [DISPLAY.get(c, c) for c in cols]

fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(
    corr, annot=True, fmt='.2f', cmap='RdBu_r',
    vmin=-1, vmax=1, ax=ax,
    xticklabels=labels, yticklabels=labels,
    linewidths=0.5, linecolor='#e0e0e0',
    annot_kws={'size': 9}, square=True,
    cbar_kws={'shrink': 0.8, 'label': 'Pearson r'}
)
ax.set_title('Feature Correlation Matrix', fontsize=14, fontweight='bold', pad=14)
ax.tick_params(axis='x', rotation=35, labelsize=9)
ax.tick_params(axis='y', rotation=0, labelsize=9)
plt.tight_layout()
fig.savefig(IMG_DIR / 'correlation_heatmap.png', dpi=180, bbox_inches='tight')
plt.close()
print('Saved: correlation_heatmap.png')

# ── 2. Cross-validation model comparison ────────────────────────────────────
y      = df['risk'].values
X_raw  = df[RAW_FEATURES].values
X_onto = df[ONTO_FEATURES].values

def make_models():
    return {
        'Random\nForest':  RandomForestClassifier(n_estimators=200, random_state=SEED, n_jobs=-1),
        'XGBoost':         XGBClassifier(n_estimators=200, random_state=SEED, eval_metric='logloss', verbosity=0),
        'LightGBM':        LGBMClassifier(n_estimators=200, random_state=SEED, verbosity=-1),
    }

SCORING = {
    'f1':       make_scorer(f1_score, zero_division=0),
    'roc_auc':  'roc_auc',
    'accuracy': 'accuracy',
}
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
results = []
for feat_name, X in [('Raw', X_raw), ('Onto', X_onto)]:
    for name, base in make_models().items():
        pipe   = Pipeline([('scaler', StandardScaler()), ('clf', base)])
        scores = cross_validate(pipe, X, y, cv=cv, scoring=SCORING)
        results.append({
            'model':    name,
            'features': feat_name,
            'f1':       scores['test_f1'].mean(),
            'roc_auc':  scores['test_roc_auc'].mean(),
            'accuracy': scores['test_accuracy'].mean(),
        })

results_df = pd.DataFrame(results)
models     = list(make_models().keys())
metrics    = ['f1', 'roc_auc', 'accuracy']
met_labels = ['F1 Score', 'ROC-AUC', 'Accuracy']
CLR = {'Raw': '#4285f4', 'Onto': '#34a853'}
x, w = np.arange(len(models)), 0.35

fig, axes = plt.subplots(1, 3, figsize=(15, 5))
fig.suptitle(
    'Model Performance: Raw vs Ontology-Enriched Features  (5-Fold CV)',
    fontsize=13, fontweight='bold', y=1.01
)

for ax, metric, mlabel in zip(axes, metrics, met_labels):
    raw_v  = [results_df[(results_df.model==m) & (results_df.features=='Raw')][metric].values[0]  for m in models]
    onto_v = [results_df[(results_df.model==m) & (results_df.features=='Onto')][metric].values[0] for m in models]

    b1 = ax.bar(x - w/2, raw_v,  w, label='X_raw',  color=CLR['Raw'],  alpha=0.88, edgecolor='white')
    b2 = ax.bar(x + w/2, onto_v, w, label='X_onto', color=CLR['Onto'], alpha=0.88, edgecolor='white')

    for bar in list(b1) + list(b2):
        ax.text(bar.get_x() + w/2, bar.get_height() + 0.002,
                f'{bar.get_height():.3f}', ha='center', va='bottom', fontsize=7.5, fontweight='600')

    for i, (rv, ov) in enumerate(zip(raw_v, onto_v)):
        delta = ov - rv
        clr   = '#2e7d32' if delta >= 0 else '#c62828'
        ax.annotate(
            f'+{delta:.3f}' if delta >= 0 else f'{delta:.3f}',
            xy=(x[i] + w/2, ov + 0.013),
            fontsize=7.5, color=clr, ha='center', fontweight='bold'
        )

    all_v = raw_v + onto_v
    ax.set_ylim(max(0, min(all_v) - 0.04), min(1.0, max(all_v) + 0.06))
    ax.set_xticks(x)
    ax.set_xticklabels(models, fontsize=9)
    ax.set_title(mlabel, fontsize=11, fontweight='bold')
    ax.set_ylabel(mlabel, fontsize=9)
    ax.legend(fontsize=8)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.spines[['top', 'right']].set_visible(False)

plt.tight_layout()
fig.savefig(IMG_DIR / 'model_comparison.png', dpi=180, bbox_inches='tight')
plt.close()
print('Saved: model_comparison.png')

# ── 3. Ablation delta F1 ─────────────────────────────────────────────────────
pivot         = results_df.pivot(index='model', columns='features', values='f1')
pivot['delta'] = pivot['Onto'] - pivot['Raw']

fig, ax = plt.subplots(figsize=(7, 4))
bar_clr = ['#34a853' if d >= 0 else '#e53935' for d in pivot['delta']]
bars    = ax.barh(pivot.index, pivot['delta'] * 100, color=bar_clr, alpha=0.88, edgecolor='white', height=0.45)
ax.axvline(0, color='#555', linewidth=0.9)

for bar, val in zip(bars, pivot['delta']):
    offset = 0.08 if val >= 0 else -0.08
    ax.text(
        bar.get_width() + offset, bar.get_y() + bar.get_height() / 2,
        f'{val*100:+.2f}%', va='center',
        ha='left' if val >= 0 else 'right',
        fontsize=10, fontweight='bold',
        color='#2e7d32' if val >= 0 else '#c62828'
    )

ax.set_xlabel('F1 Score Change (percentage points)', fontsize=10)
ax.set_title('F1 Improvement from Ontology Features\n(X_onto vs X_raw, 5-Fold CV)', fontsize=11, fontweight='bold')
ax.spines[['top', 'right']].set_visible(False)
ax.grid(axis='x', alpha=0.3, linestyle='--')
plt.tight_layout()
fig.savefig(IMG_DIR / 'ablation_delta.png', dpi=180, bbox_inches='tight')
plt.close()
print('Saved: ablation_delta.png')

# ── 4. Risk distribution ─────────────────────────────────────────────────────
feat_pairs = [
    ('hba1c',           'HbA1c (%)'),
    ('fasting_glucose', 'Fasting Glucose (mg/dL)'),
    ('bmi',             'BMI (kg/m2)'),
]
palette = {0: '#4285f4', 1: '#e53935'}

fig, axes = plt.subplots(1, 3, figsize=(13, 4))
fig.suptitle('Feature Distributions by Risk Class', fontsize=12, fontweight='bold')

for ax, (feat, label) in zip(axes, feat_pairs):
    for rv, color in palette.items():
        subset = df[df['risk'] == rv][feat]
        ax.hist(subset, bins=30, alpha=0.65, color=color,
                label=f'Risk={rv}', edgecolor='white', linewidth=0.4)
    ax.set_xlabel(label, fontsize=9)
    ax.set_ylabel('Count', fontsize=9)
    ax.set_title(label, fontsize=10, fontweight='bold')
    ax.legend(fontsize=8)
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='y', alpha=0.3, linestyle='--')

plt.tight_layout()
fig.savefig(IMG_DIR / 'risk_distribution.png', dpi=180, bbox_inches='tight')
plt.close()
print('Saved: risk_distribution.png')

print('\nAll charts saved to docs/images/')
