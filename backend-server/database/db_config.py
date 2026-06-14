from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.cloud.database.models import Base

DATABASE_URL = "mysql+pymysql://root:ngocquy@localhost:3306/dms_python"

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    print("Đang kết nối tới MySQL và khởi tạo bảng...")
    try:
        Base.metadata.create_all(bind=engine)
        print("Tạo cơ sở dữ liệu thành công trong MySQL!")
    except Exception as e:
        print(f"Lỗi kết nối MySQL: {e}")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()