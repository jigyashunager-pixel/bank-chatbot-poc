from sqlalchemy import create_engine, Column, String, Integer, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class ActionModel(Base):
    __tablename__ = "ACTIONS"

    action_id = Column('ACTION_ID', String(50), primary_key=True)
    status = Column('STATUS', String(50), default="Draft")

    # The relationship connector links the Actions to multiple variants
    variants = relationship("VariantModel", primaryjoin="ActionModel.action_id == VariantModel.action_id", back_populates="parent_action", cascade="all, delete-orphan")


class VariantModel(Base):
    __tablename__ = 'VARIANTS'

    id = Column('ID', Integer, primary_key=True, autoincrement=True)
    variant_name = Column('VARIANT_NAME', String(100), nullable=False)
    category = Column('CATEGORY', String(50), nullable=False)

    # Foreign key ties the variant directly to the a specific Action ID row
    action_id = Column('ACTION_ID', String(50), ForeignKey('ACTIONS.ACTION_ID'), nullable=False)

    # Back refrence of the variant to the main parent_action
    parent_action = relationship("ActionModel", back_populates="variants")
