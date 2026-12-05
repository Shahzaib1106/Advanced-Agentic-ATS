class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)

    required_skills: Mapped[str] = mapped_column(Text, default="[]")
    preferred_skills: Mapped[str] = mapped_column(Text, default="[]")

    min_experience_years: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )
    max_experience_years: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )
    education_requirements: Mapped[str] = mapped_column(Text, default="[]")
    responsibilities: Mapped[str] = mapped_column(Text, default="[]")
    extraction_metadata: Mapped[str] = mapped_column(Text, default="{}")

    status: Mapped[str] = mapped_column(String(30), default="draft")
    created_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )