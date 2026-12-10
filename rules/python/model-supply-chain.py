import joblib
import numpy as np
import torch
from datasets import load_dataset
from transformers import AutoModelForCausalLM, pipeline

# ruleid: hf-trust-remote-code
model = AutoModelForCausalLM.from_pretrained("someorg/custom-model", trust_remote_code=True)
# ok: hf-trust-remote-code
pinned = AutoModelForCausalLM.from_pretrained("someorg/custom-model", trust_remote_code=True,
                                              revision="3f9c2a1b7e5d4c6a8b0f1e2d3c4b5a6978877665")
# ruleid: hf-trust-remote-code
gen = pipeline("text-generation", model="someorg/custom-model", trust_remote_code=True)
# ruleid: hf-trust-remote-code
ds = load_dataset("someorg/data", trust_remote_code=True)
# ok: hf-trust-remote-code
plain = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.1-8B")

# ruleid: unsafe-model-deserialization
state = torch.load("downloaded/model.pt")
# ok: unsafe-model-deserialization
state = torch.load("downloaded/model.pt", weights_only=True)
# ruleid: unsafe-model-deserialization
arr = np.load("embeddings.npy", allow_pickle=True)
# ok: unsafe-model-deserialization
arr = np.load("embeddings.npy")
# ruleid: unsafe-model-deserialization
clf = joblib.load("uploads/classifier.joblib")
