from datetime import datetime
from sqlalchemy import Integer, String, Text, DateTime, JSON, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from . import Base


class Tool(Base):
    __tablename__ = "tools"
    __table_args__ = ({"schema": "tools"}, UniqueConstraint("name", "version", name="uq_tool_name_version"))

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    entrypoint: Mapped[str] = mapped_column(String(255), nullable=False)  # module:function
    input_schema: Mapped[dict] = mapped_column(JSON, default=dict)
    output_schema: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(50), default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    created_by_agent_version: Mapped[str | None] = mapped_column(String(50))

    dependencies: Mapped[list["ToolDependency"]] = relationship("ToolDependency", back_populates="tool", cascade="all, delete-orphan")


class ToolDependency(Base):
    __tablename__ = "tool_dependencies"
    __table_args__ = {"schema": "tools"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tool_id: Mapped[int] = mapped_column(ForeignKey("tools.tools.id", ondelete="CASCADE"))
    depends_on_tool_id: Mapped[int] = mapped_column(ForeignKey("tools.tools.id", ondelete="CASCADE"))

    tool: Mapped[Tool] = relationship("Tool", foreign_keys=[tool_id], back_populates="dependencies")
    depends_on: Mapped[Tool] = relationship("Tool", foreign_keys=[depends_on_tool_id])


class ToolExecution(Base):
    __tablename__ = "tool_executions"
    __table_args__ = {"schema": "tools"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tool_id: Mapped[int] = mapped_column(ForeignKey("tools.tools.id"))
    tool_version: Mapped[str] = mapped_column(String(50))
    goal_id: Mapped[int | None] = mapped_column(Integer)
    workflow_id: Mapped[int | None] = mapped_column(Integer)
    inputs: Mapped[dict] = mapped_column(JSON)
    outputs: Mapped[dict | None] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(50), default="started")
    error: Mapped[str | None] = mapped_column(Text)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime)

