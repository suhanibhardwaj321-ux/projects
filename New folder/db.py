from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Aapka Database URL
DATABASE_URL = "mysql+pymysql://21qkkHZaZWtRj41.root:b2OmzRirPkaICXxr@gateway01.ap-southeast-1.prod.aws.tidbcloud.com:4000/test"

# Engine setup
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={
        "ssl": {"ssl_verify_cert": False} # TiDB Cloud ke liye ye configuration sahi hai
    }
)

SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()