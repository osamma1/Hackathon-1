import React from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import Heading from '@theme/Heading';
import styles from './index.module.css';
import Chatbot from '@site/src/components/Chatbot';

function HomepageHeader() {
  const { siteConfig } = useDocusaurusContext();
  return (
    <header className={clsx('hero', styles.heroBanner)}>
      <div className={styles.heroOverlay} />
      <div className="container">
        <Heading as="h1" className={clsx('hero__title', styles.title)}>
          {siteConfig.title}
        </Heading>
        <p className={clsx('hero__subtitle', styles.subtitle)}>
          {siteConfig.tagline}
        </p>
        <div className={styles.buttons}>
          <Link
            className="button button--secondary button--lg"
            to="/docs/intro">
            Start Reading
          </Link>
        </div>
      </div>
    </header>
  );
}

export default function Home() {
  const { siteConfig } = useDocusaurusContext();
  return (
    <Layout
      title={`Hello from ${siteConfig.title}`}
      description="Experimental Book on Physical AI">
      <HomepageHeader />
      <main className={styles.mainContent}>
        <section className={styles.features}>
          <div className="container">
            <div className="row">
              <div className={clsx('col col--4')}>
                <div className={styles.featureCard}>
                  <h3>🧠 Integrated RAG Chatbot</h3>
                  <p>Ask questions about the book content directly with our AI assistant.</p>
                </div>
              </div>
              <div className={clsx('col col--4')}>
                <div className={styles.featureCard}>
                  <h3>📚 Interactive Learning</h3>
                  <p>Select any text to get instant explanations and deeper context.</p>
                </div>
              </div>
              <div className={clsx('col col--4')}>
                <div className={styles.featureCard}>
                  <h3>🤖 Physical AI Focus</h3>
                  <p>Deep dive into Humanoid Robotics and modern AI physical interactions.</p>
                </div>
              </div>
            </div>
          </div>
        </section>
      </main>
      <Chatbot />
    </Layout>
  );
}
