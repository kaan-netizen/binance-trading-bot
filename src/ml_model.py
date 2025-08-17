import numpy as np
import pandas as pd
import logging
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping
import os
import joblib

class LSTMPredictor:
    def __init__(self, sequence_length=60, model_path='models'):
        self.sequence_length = sequence_length
        self.model_path = model_path
        self.model = None
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        self.is_trained = False
        self.logger = logging.getLogger(__name__)
        
        # Model klasörünü oluştur
        os.makedirs(model_path, exist_ok=True)
        
        # TensorFlow log seviyesini ayarla
        tf.get_logger().setLevel('ERROR')
    
    def prepare_data(self, df, target_column='close'):
        """Veriyi LSTM için hazırla"""
        try:
            # Temel fiyat verilerini kullan
            basic_columns = ['open', 'high', 'low', 'close', 'volume']
            
            # Mevcut sütunları kontrol et
            available_columns = [col for col in basic_columns if col in df.columns]
            
            if len(available_columns) < 4:
                self.logger.error("Temel fiyat sütunları bulunamadı")
                return None, None, None, None
            
            # Veriyi temizle ve hazırla
            df_clean = df[available_columns].copy()
            
            # NaN değerleri forward fill ile doldur
            df_clean = df_clean.fillna(method='ffill').fillna(method='bfill')
            
            # Hala NaN var mı kontrol et
            if df_clean.isnull().any().any():
                self.logger.error("Veri temizlenemedi, NaN değerler kaldı")
                return None, None, None, None
            
            if len(df_clean) < self.sequence_length + 20:
                self.logger.error(f"Yeterli veri yok: {len(df_clean)} satır (min: {self.sequence_length + 20})")
                return None, None, None, None
            
            # Basit normalleştirme (min-max scaling)
            scaled_data = np.zeros_like(df_clean.values)
            for i, col in enumerate(available_columns):
                col_data = df_clean[col].values
                col_min, col_max = col_data.min(), col_data.max()
                if col_max > col_min:
                    scaled_data[:, i] = (col_data - col_min) / (col_max - col_min)
                else:
                    scaled_data[:, i] = 0.5  # Sabit değer için
            
            # Sequence'leri oluştur
            X, y = [], []
            target_idx = available_columns.index(target_column)
            
            for i in range(self.sequence_length, len(scaled_data)):
                X.append(scaled_data[i-self.sequence_length:i])
                y.append(scaled_data[i, target_idx])
            
            X, y = np.array(X), np.array(y)
            
            # Train/test split (son %20 test için)
            split_idx = int(len(X) * 0.8)
            X_train, X_test = X[:split_idx], X[split_idx:]
            y_train, y_test = y[:split_idx], y[split_idx:]
            
            self.logger.info(f"Veri hazırlandı: Train={X_train.shape}, Test={X_test.shape}")
            self.feature_columns = available_columns
            self.data_stats = {
                'min_values': df_clean.min().to_dict(),
                'max_values': df_clean.max().to_dict()
            }
            
            return X_train, X_test, y_train, y_test
            
        except Exception as e:
            self.logger.error(f"Veri hazırlama hatası: {e}")
            return None, None, None, None
    
    def build_model(self, input_shape):
        """LSTM modelini oluştur"""
        try:
            model = Sequential([
                LSTM(50, return_sequences=True, input_shape=input_shape),
                Dropout(0.2),
                LSTM(50, return_sequences=True),
                Dropout(0.2),
                LSTM(50),
                Dropout(0.2),
                Dense(25),
                Dense(1)
            ])
            
            model.compile(
                optimizer='adam',
                loss='mean_squared_error',
                metrics=['mae']
            )
            
            return model
            
        except Exception as e:
            self.logger.error(f"Model oluşturma hatası: {e}")
            return None
    
    def train(self, df, epochs=50, batch_size=32, validation_split=0.2):
        """Modeli eğit"""
        try:
            self.logger.info("Model eğitimi başlıyor...")
            
            # Veriyi hazırla
            X_train, X_test, y_train, y_test = self.prepare_data(df)
            if X_train is None:
                return False
            
            # Model oluştur
            self.model = self.build_model((X_train.shape[1], X_train.shape[2]))
            if self.model is None:
                return False
            
            # Early stopping
            early_stopping = EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True
            )
            
            # Eğitim
            history = self.model.fit(
                X_train, y_train,
                epochs=epochs,
                batch_size=batch_size,
                validation_split=validation_split,
                callbacks=[early_stopping],
                verbose=0
            )
            
            # Test performansı
            if len(X_test) > 0:
                test_predictions = self.model.predict(X_test, verbose=0)
                mae = mean_absolute_error(y_test, test_predictions)
                mse = mean_squared_error(y_test, test_predictions)
                
                self.logger.info(f"Test MAE: {mae:.6f}, MSE: {mse:.6f}")
            
            # Modeli kaydet
            self.save_model()
            self.is_trained = True
            
            self.logger.info("Model eğitimi tamamlandı")
            return True
            
        except Exception as e:
            self.logger.error(f"Model eğitim hatası: {e}")
            return False
    
    def predict_next_prices(self, df, steps=5):
        """Sonraki fiyatları tahmin et"""
        try:
            if not self.is_trained and not self.load_model():
                self.logger.error("Model yüklü değil")
                return None
            
            if not hasattr(self, 'feature_columns') or not hasattr(self, 'data_stats'):
                self.logger.error("Model veri istatistikleri eksik")
                return None
            
            # Temel sütunları kullan
            available_columns = self.feature_columns
            df_clean = df[available_columns].copy()
            
            # NaN temizleme
            df_clean = df_clean.fillna(method='ffill').fillna(method='bfill')
            
            if len(df_clean) < self.sequence_length:
                self.logger.error("Tahmin için yeterli veri yok")
                return None
            
            # Son sequence'i al ve normalleştir
            last_data = df_clean[-self.sequence_length:].values
            scaled_sequence = np.zeros_like(last_data)
            
            for i, col in enumerate(available_columns):
                col_min = self.data_stats['min_values'][col]
                col_max = self.data_stats['max_values'][col]
                if col_max > col_min:
                    scaled_sequence[:, i] = (last_data[:, i] - col_min) / (col_max - col_min)
                else:
                    scaled_sequence[:, i] = 0.5
            
            predictions = []
            current_sequence = scaled_sequence.copy()
            close_idx = available_columns.index('close')
            
            for _ in range(steps):
                # Tahmin yap
                X = current_sequence.reshape(1, self.sequence_length, len(available_columns))
                pred_scaled = self.model.predict(X, verbose=0)[0][0]
                
                # Orijinal ölçeğe çevir
                close_min = self.data_stats['min_values']['close']
                close_max = self.data_stats['max_values']['close']
                pred_price = pred_scaled * (close_max - close_min) + close_min
                predictions.append(pred_price)
                
                # Sequence'i güncelle
                new_row = current_sequence[-1].copy()
                new_row[close_idx] = pred_scaled
                current_sequence = np.vstack([current_sequence[1:], new_row])
            
            return np.array(predictions)
            
        except Exception as e:
            self.logger.error(f"Tahmin hatası: {e}")
            return None
    
    def get_price_direction_signal(self, df):
        """Fiyat yönü sinyali ver (yukarı/aşağı/belirsiz)"""
        try:
            predictions = self.predict_next_prices(df, steps=3)
            if predictions is None:
                return "BELIRSIZ", 0.0
            
            current_price = df['close'].iloc[-1]
            
            # Ortalama tahmin fiyatı
            avg_prediction = np.mean(predictions)
            change_percent = (avg_prediction - current_price) / current_price * 100
            
            # Güven seviyesi (tahminlerin tutarlılığı)
            consistency = 1.0 - (np.std(predictions) / current_price)
            confidence = max(0.0, min(1.0, consistency))
            
            if change_percent > 0.5 and confidence > 0.6:
                return "YUKARI", confidence
            elif change_percent < -0.5 and confidence > 0.6:
                return "ASAGI", confidence
            else:
                return "BELIRSIZ", confidence
                
        except Exception as e:
            self.logger.error(f"Sinyal üretme hatası: {e}")
            return "BELIRSIZ", 0.0
    
    def save_model(self):
        """Modeli kaydet"""
        try:
            if self.model is not None:
                model_file = os.path.join(self.model_path, 'lstm_model.h5')
                scaler_file = os.path.join(self.model_path, 'scaler.pkl')
                
                self.model.save(model_file)
                joblib.dump(self.scaler, scaler_file)
                
                self.logger.info(f"Model kaydedildi: {model_file}")
                return True
        except Exception as e:
            self.logger.error(f"Model kaydetme hatası: {e}")
            return False
    
    def load_model(self):
        """Modeli yükle"""
        try:
            model_file = os.path.join(self.model_path, 'lstm_model.h5')
            scaler_file = os.path.join(self.model_path, 'scaler.pkl')
            
            if os.path.exists(model_file) and os.path.exists(scaler_file):
                self.model = load_model(model_file)
                self.scaler = joblib.load(scaler_file)
                self.is_trained = True
                
                self.logger.info("Model başarıyla yüklendi")
                return True
            else:
                self.logger.warning("Model dosyası bulunamadı")
                return False
                
        except Exception as e:
            self.logger.error(f"Model yükleme hatası: {e}")
            return False
    
    def get_model_info(self):
        """Model bilgilerini getir"""
        try:
            info = {
                'is_trained': self.is_trained,
                'sequence_length': self.sequence_length,
                'model_path': self.model_path,
                'feature_count': len(self.feature_columns) if hasattr(self, 'feature_columns') else 0,
                'features': self.feature_columns if hasattr(self, 'feature_columns') else [],
                'model_exists': os.path.exists(os.path.join(self.model_path, 'lstm_model.h5')),
                'stats_available': hasattr(self, 'data_stats')
            }
            
            # Model dosya boyutları
            model_file = os.path.join(self.model_path, 'lstm_model.h5')
            if os.path.exists(model_file):
                info['model_size_mb'] = round(os.path.getsize(model_file) / (1024*1024), 2)
            
            return info
            
        except Exception as e:
            self.logger.error(f"Model bilgisi alınamadı: {e}")
            return {}
    
    def get_prediction_accuracy(self, df, test_size=50):
        """Tahmin doğruluğunu hesapla"""
        try:
            if not self.is_trained:
                return None
            
            # Test verisi hazırla
            X_train, X_test, y_train, y_test = self.prepare_data(df)
            if X_test is None or len(X_test) < test_size:
                return None
            
            # Son test_size kadar veriyi kullan
            X_test_sample = X_test[-test_size:]
            y_test_sample = y_test[-test_size:]
            
            # Tahminler yap
            predictions = self.model.predict(X_test_sample, verbose=0)
            
            # Metrikler hesapla
            mae = mean_absolute_error(y_test_sample, predictions)
            mse = mean_squared_error(y_test_sample, predictions)
            rmse = np.sqrt(mse)
            
            # Yön doğruluğu (artma/azalma)
            actual_direction = np.diff(y_test_sample.flatten()) > 0
            pred_direction = np.diff(predictions.flatten()) > 0
            direction_accuracy = np.mean(actual_direction == pred_direction) if len(actual_direction) > 0 else 0
            
            return {
                'mae': float(mae),
                'mse': float(mse), 
                'rmse': float(rmse),
                'direction_accuracy': float(direction_accuracy),
                'test_samples': test_size
            }
            
        except Exception as e:
            self.logger.error(f"Doğruluk hesaplama hatası: {e}")
            return None