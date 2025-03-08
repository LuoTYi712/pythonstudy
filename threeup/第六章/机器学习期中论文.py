# 1. 绘制混淆矩阵（以XGBoost为例）
def plot_confusion_matrix(y_true, y_pred, model_name):
    cm = confusion_matrix(y_true, y_pred)
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=['未购买', '购买'],
                yticklabels=['未购买', '购买'])
    plt.xlabel('预测类别', fontsize=12)
    plt.ylabel('真实类别', fontsize=12)
    plt.title(f'{model_name}模型混淆矩阵', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(f'{model_name}_confusion_matrix.png', dpi=300)
    plt.show()


plot_confusion_matrix(y_test, models['XGBoost'].predict(X_test), 'XGBoost')


# 2. 绘制特征重要性图（以XGBoost为例）
def plot_feature_importance(model, feature_names):
    # 获取特征重要性
    importances = model.named_steps['classifier'].feature_importances_
    # 特征名称（处理独热编码后的特征）
    processed_feature_names = numeric_features + ['is_member_1']
    # 排序
    indices = np.argsort(importances)[::-1]

    plt.figure(figsize=(10, 6))
    plt.bar(range(len(importances)), importances[indices], align='center')
    plt.xticks(range(len(importances)), [processed_feature_names[i] for i in indices], rotation=45, ha='right')
    plt.xlabel('特征名称', fontsize=12)
    plt.ylabel('重要性得分', fontsize=12)
    plt.title('XGBoost模型特征重要性', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('xgb_feature_importance.png', dpi=300)
    plt.show()


plot_feature_importance(xgb_pipeline, features)
# 3. 绘制多模型ROC曲线对比
plt.figure(figsize=(10, 8))
for name, model in models.items():
    y_prob = model.predict_proba(X_test)[:, 1]
    fpr, tpr, _ = roc_curve(y_test, y_prob)
    auc = roc_auc_score(y_test, y_prob)
    plt.plot(fpr, tpr, label=f'{name} (AUC = {auc:.4f})', linewidth=2)
plt.plot([0, 1], [0, 1], 'k--', linewidth=1, label='随机猜测')
plt.xlabel('假正例率（FPR）', fontsize=12)
plt.ylabel('真正例率（TPR）', fontsize=12)
plt.title('三种模型ROC曲线对比', fontsize=14, fontweight='bold')
plt.legend(loc='lower right', fontsize=11)
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('model_roc_comparison.png', dpi=300)
plt.show()
# 4. 整理测试集性能对比表
test_metrics_df = pd.DataFrame(test_results).T
test_metrics_df = test_metrics_df.round(4)
print("\n三种模型测试集性能对比表：")
print(test_metrics_df)
test_metrics_df.to_csv('model_performance.csv', encoding='utf-8-sig')