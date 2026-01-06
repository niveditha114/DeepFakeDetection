# image.py
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, TimeDistributed, LSTM, Dense, Dropout
from tensorflow.keras.applications import Xception
from tensorflow.keras.optimizers import Adam

def build_cnn_lstm(num_frames=10, img_size=(224,224,3), lstm_units=128, dropout=0.5, lr=1e-4):
    # base CNN (feature extractor)
    base_cnn = Xception(weights='imagenet', include_top=False, pooling='avg', input_shape=img_size)

    # Freeze most layers initially (optional)
    for layer in base_cnn.layers[:-20]:
        layer.trainable = False

    inp = Input(shape=(num_frames, img_size[0], img_size[1], img_size[2]))
    x = TimeDistributed(base_cnn)(inp)   # shape -> (batch, num_frames, features)
    x = LSTM(lstm_units, return_sequences=False)(x)
    x = Dropout(dropout)(x)
    out = Dense(1, activation='sigmoid')(x)

    model = Model(inputs=inp, outputs=out)
    model.compile(optimizer=Adam(lr), loss='binary_crossentropy', metrics=['accuracy'])
    return model
