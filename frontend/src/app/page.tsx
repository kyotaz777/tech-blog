type Article = {
  id: number;
  title: string;
};

export default async function Home() {
  const response = await fetch("http://backend:8000/articles", {
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("記事の取得に失敗しました");
  }

  const articles: Article[] = await response.json();

  return (
    <main>
      <h1>My Tech Blog</h1>
      <p>AWS・Docker・Pythonの学習記録</p>

      <h2>記事一覧</h2>
      <ul>
        {articles.map((article) => (
          <li key={article.id}>{article.title}</li>
        ))}
      </ul>
    </main>
  );
}