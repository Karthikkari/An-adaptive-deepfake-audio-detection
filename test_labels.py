# test_labels.py
from training.data_loader import DeepfakeDataLoader
import numpy as np

loader = DeepfakeDataLoader()
(X_train, y_train), (X_val, y_val), (X_test, y_test) = loader.prepare_data(max_samples=50)

print("Label shapes:")
print(f"  y_train: {y_train.shape}, dtype: {y_train.dtype}")
print(f"  y_val: {y_val.shape}, dtype: {y_val.dtype}")
print(f"  y_test: {y_test.shape}, dtype: {y_test.dtype}")

print("\nLabel values:")
print(f"  y_train unique: {np.unique(y_train)}")
print(f"  y_val unique: {np.unique(y_val)}")
print(f"  y_test unique: {np.unique(y_test)}")

print("\nSample labels:")
print(f"  First 10 training labels: {y_train[:10]}")