import { Link } from "react-router-dom";

function Home() {
  const features = [
    {
      icon: "📄",
      title: "AI Resume Analyzer",
      description:
        "Analyze your resume and discover strengths, weaknesses and improvement suggestions."
    },
    {
      icon: "🎯",
      title: "Smart Job Matching",
      description:
        "Find suitable job opportunities based on your resume skills and qualifications."
    },
    {
      icon: "📊",
      title: "Skill Gap Analysis",
      description:
        "Identify missing skills and understand what employers expect from your target role."
    },
    {
      icon: "🚀",
      title: "Learning Roadmap",
      description:
        "Get a personalized learning roadmap to improve your skills and career readiness."
    }
  ];

  const steps = [
    {
      number: "01",
      title: "Upload Your Resume",
      description: "Upload your PDF or DOCX resume to HireX."
    },
    {
      number: "02",
      title: "Get AI Analysis",
      description: "AI analyzes your skills, projects and qualifications."
    },
    {
      number: "03",
      title: "Build Your Career",
      description: "Discover jobs and follow your personalized roadmap."
    }
  ];

  return (
    <main className="home">

      {/* HERO SECTION */}
      <section className="hero-section">
        <div className="hero-content">

          <span className="hero-label">
            AI-POWERED CAREER PLATFORM
          </span>

          <h1>
            Your Resume Deserves a
            <span> Better Future.</span>
          </h1>

          <p className="hero-description">
            Analyze your resume, discover the right job opportunities,
            identify skill gaps, and build a personalized career roadmap
            with AI-powered intelligence.
          </p>

          <div className="hero-buttons">
            <Link to="/register" className="primary-btn">
              Analyze My Resume →
            </Link>

            <Link to="/login" className="secondary-btn">
              Explore HireX
            </Link>
          </div>

          <div className="hero-trust">
            <span>✓ AI-powered analysis</span>
            <span>✓ Smart job matching</span>
            <span>✓ Personalized roadmap</span>
          </div>

        </div>

        {/* AI PREVIEW CARD */}
        <div className="hero-card">
          <div className="hero-card-top">
            <div>
              <span className="preview-label">AI PREVIEW</span>
              <h3>Resume Analysis</h3>
            </div>
            <span className="preview-icon">✦</span>
          </div>

          <div className="resume-preview-icon">📄</div>

          <p className="score-label">Sample Resume Score</p>

          <div className="score">85%</div>

          <div className="score-progress">
            <span />
          </div>

          <div className="mini-tags">
            <span>✓ Skills</span>
            <span>✓ Projects</span>
            <span>✓ Experience</span>
          </div>

          <p className="preview-note">
            Example preview — your score depends on your resume.
          </p>
        </div>
      </section>

      {/* FEATURES */}
      <section className="features-section">
        <div className="section-heading">
          <span className="section-label">WHAT HIREX OFFERS</span>
          <h2>Everything You Need to Move Forward</h2>
          <p>
            Powerful AI tools designed to support your career journey.
          </p>
        </div>

        <div className="features-grid">
          {features.map((feature, index) => (
            <article className="feature-card" key={index}>
              <div className="feature-icon">{feature.icon}</div>
              <h3>{feature.title}</h3>
              <p>{feature.description}</p>
            </article>
          ))}
        </div>
      </section>

      {/* HOW IT WORKS */}
      <section className="how-section">
        <div className="section-heading">
          <span className="section-label">SIMPLE PROCESS</span>
          <h2>How HireX Works</h2>
          <p>Three simple steps to get started with your career journey.</p>
        </div>

        <div className="steps-grid">
          {steps.map((step) => (
            <article className="step-card" key={step.number}>
              <span className="step-number">{step.number}</span>
              <h3>{step.title}</h3>
              <p>{step.description}</p>
            </article>
          ))}
        </div>
      </section>

      {/* FINAL CTA */}
      <section className="home-cta">
        <span className="section-label">YOUR NEXT STEP STARTS HERE</span>
        <h2>Ready to Build Your Career with HireX?</h2>
        <p>
          Start analyzing your resume and discover opportunities
          that match your skills.
        </p>

        <Link to="/register" className="primary-btn">
          Get Started for Free →
        </Link>
      </section>

    </main>
  );
}

export default Home;