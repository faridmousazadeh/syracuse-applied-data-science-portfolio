"""New small image-classification demonstration of the neural network methods.
Run: python neural_networks.py --epochs 5
Downloads public CIFAR-10 on first use; not the historic course experiment.
"""
import argparse
import tensorflow as tf

def model_for(normalized):
    layers = [tf.keras.layers.Input(shape=(32,32,3)), tf.keras.layers.Flatten(),
              tf.keras.layers.Dense(128, use_bias=not normalized)]
    if normalized:
        layers.append(tf.keras.layers.BatchNormalization())
    layers += [tf.keras.layers.Activation("relu"),
               tf.keras.layers.Dropout(.2),
               tf.keras.layers.Dense(10, activation="softmax")]
    model = tf.keras.Sequential(layers)
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=.001),
                  loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    return model

def run(epochs):
    tf.keras.utils.set_random_seed(19)
    (train_x, train_y), (test_x, test_y) = tf.keras.datasets.cifar10.load_data()
    train_x, test_x = train_x.astype("float32")/255, test_x.astype("float32")/255
    val_x, val_y = train_x[-5000:], train_y[-5000:]
    train_x, train_y = train_x[:-5000], train_y[:-5000]
    candidates = []
    for normalized in (False, True):
        model = model_for(normalized)
        history = model.fit(train_x, train_y, validation_data=(val_x,val_y), epochs=epochs,
            batch_size=128, verbose=2, callbacks=[tf.keras.callbacks.EarlyStopping(
                monitor="val_loss", patience=2, restore_best_weights=True)])
        candidates.append((min(history.history["val_loss"]), normalized, model))
    _, normalized, selected = min(candidates, key=lambda item: item[0])
    print("Selected batch normalization:", normalized)
    print("Held-out evaluation:", selected.evaluate(test_x, test_y, verbose=0, return_dict=True))

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--epochs", type=int, default=5)
    run(p.parse_args().epochs)
