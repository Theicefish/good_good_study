# micro_models.py

def run_kp001(top_k):
    """
    输入：top_k（检索条数），一个整数，比如 1 到 50
    输出：一个列表，20 个 0~1 之间的数字，代表"回答质量"
    
    曲线形状：倒 U 型。top_k 太小质量低，太大也低，中间某个值最高。
    """
    # 第一步：定义曲线在哪些 top_k 位置上取点（从 1 到 50，均匀取 20 个）
    x_values = [1 + i * (50 - 1) / 19 for i in range(20)]
    # 上面这行的意思：i 从 0 到 19，x 从 1 均匀走到 50
    
    # 第二步：对每个 x，用二次函数算一个 y
    y_values = []
    for x in x_values:
        # 倒 U 型公式：y = 1 - 0.002 * (x - 15)^2
        # 当 x=15 时，y=1（最高点）；x 离 15 越远，y 越小
        y = 0.6 - 0.0005 * (x - 25) ** 2
        # 防止 y 变成负数（x 很大时公式会算出负的，我们把它压到 0）
        if y < 0:
            y = 0
        y_values.append(y)
    
    # 第三步：返回这 20 个 y 值
    return y_values


# ===== 下面是测试代码，直接运行这个文件就能看到结果 =====
if __name__ == "__main__":
    result = run_kp001(top_k=10)
    print("曲线上的20个点：")
    for i, y in enumerate(result):
        # 用星号数量粗略表示高度，方便肉眼看出形状
        bar = "★" * int(y * 40)
        print(f"第{i+1:2d}个点: {y:.3f}  {bar}")


def run_kp002(threshold):
    """
    输入：threshold（阈值），0 到 1 之间的小数
    输出：两个列表，分别是精确率和召回率随阈值变化的 20 个点
    """
    x_values = [i / 19 for i in range(20)]   # 0 到 1，均匀 20 个点
    
    precision_values = []
    recall_values = []
    for x in x_values:
        precision = x              # 阈值越高，精确率越高（线性上升）
        recall = 1 - x             # 阈值越高，召回率越低（线性下降）
        precision_values.append(precision)
        recall_values.append(recall)
    
    return precision_values, recall_values


if __name__ == "__main__":
    p, r = run_kp002(0.5)
    print("\n精确率曲线：")
    for i, v in enumerate(p):
        print(f"第{i+1:2d}个点: {v:.3f}  {'★' * int(v * 40)}")
    print("\n召回率曲线：")
    for i, v in enumerate(r):
        print(f"第{i+1:2d}个点: {v:.3f}  {'★' * int(v * 40)}")