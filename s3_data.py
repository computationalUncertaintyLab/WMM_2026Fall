#mcandrew

from io import BytesIO

import boto3
import pandas as pd
import streamlit as st

AWS_S3_BUCKET    = "wmm-2026fall"
INTERACTIONS_KEY = "interactions.csv"

@st.cache_resource
def get_s3_client():
    return boto3.client(
        "s3",
        aws_access_key_id=st.secrets["AWS_ACCESS_KEY_ID"],
        aws_secret_access_key=st.secrets["AWS_SECRET_ACCESS_KEY"]
    )

def read_interactions_uncached():
    """Always hits S3. Use this anywhere a decision or a write depends on the data."""
    s3_obj = get_s3_client().get_object(Bucket=AWS_S3_BUCKET, Key=INTERACTIONS_KEY)
    return pd.read_csv(BytesIO(s3_obj['Body'].read()))

@st.cache_data(ttl=30, show_spinner=False)
def load_interactions():
    """Cached copy shared across all sessions, for display only."""
    return read_interactions_uncached()

def write_interactions(dataset):
    get_s3_client().put_object(Bucket=AWS_S3_BUCKET, Key=INTERACTIONS_KEY, Body=dataset.to_csv(index=False).encode('utf-8'))
    load_interactions.clear()
