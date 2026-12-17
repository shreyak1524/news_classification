import { Card, PageHead } from "../components/ui.jsx";
import { Workflow } from "./Overview.jsx";

const STACK = [
  ["Python", "Backend and ML code"],
  ["pandas, openpyxl", "Read and reshape the Excel dataset"],
  ["scikit-learn", "TF-IDF, Logistic Regression, metrics"],
  ["joblib", "Save and load the trained model"],
  ["GNews API", "Live news headlines"],
  ["React, Vite, Recharts", "Dashboard and charts"],
  ["Vercel", "Hosting and Python serverless functions"],
];

export default function About() {
  return (
    <>
      <PageHead title="About the project">How the news topic classifier is built and evaluated.</PageHead>
      <div className="grid two">
        <Card title="Objective">
          <p>Automatically assign a news headline or article to a topic, covering the full workflow of a text-classification project: data, training, evaluation, saved model and live predictions.</p>
        </Card>
        <Card title="Problem statement">
          <p>Newsrooms and readers deal with a constant stream of articles. Sorting them by topic by hand is slow, so a model that predicts the category from the text alone makes organising and searching news faster.</p>
        </Card>
      </div>
      <Card title="Machine learning pipeline">
        <Workflow />
      </Card>
      <div className="grid two">
        <Card title="Data preprocessing">
          <p>The Excel file has one category per column. Each column heading becomes a label and each non-empty cell a training sample. Whitespace is tidied and exact duplicates are removed, so the same sentence can never land in both the training and test sets.</p>
        </Card>
        <Card title="TF-IDF feature extraction">
          <p>Term frequency–inverse document frequency turns text into numbers. Words that are distinctive for a topic get a high weight, while common words get a low one. The vectorizer lowercases text, ignores English stop words and uses single words and two-word phrases.</p>
        </Card>
        <Card title="Logistic Regression classification">
          <p>The classifier learns how strongly each word or phrase supports each category and outputs a probability for every category. The highest probability is the prediction, and the top three are shown with their confidence.</p>
        </Card>
        <Card title="Model evaluation">
          <p>The data is split 80/20 before anything is learned, and the vectorizer and classifier are fitted on the training part only, so there is no data leakage. Accuracy, precision, recall, F1-score and the confusion matrix are computed on the held-out test samples.</p>
        </Card>
      </div>
      <Card title="Technologies used">
        <ul className="stack">
          {STACK.map(([n, d]) => (
            <li key={n}>
              <strong>{n}</strong>
              <span>{d}</span>
            </li>
          ))}
        </ul>
      </Card>
      <Card title="Limitations">
        <p>The training samples are synthetic headlines written for this project, so the reported accuracy applies to similar text and real news will likely score lower. Each headline has one label, and only six categories exist, so other topics are forced into the closest one.</p>
      </Card>
    </>
  );
}
