# import pickle
# from sklearn.feature_extraction.text import CountVectorizer, TfidfTransformer
# from sklearn.metrics.pairwise import cosine_similarity
# from bs4 import BeautifulSoup

# class Indexer:
#     def __init__(self, filename):
#         self.filename = filename
#         self.documents = self._retrieve_documents()
#         print("Retrieved documents:", self.documents)

#         self.vectorizer = CountVectorizer(stop_words='english')
#         self.term_matrix = self.vectorizer.fit_transform(self.documents)
#         self.transformer = TfidfTransformer()
#         self.tfidf_matrix = self.transformer.fit_transform(self.term_matrix)
#         print("TF-IDF matrix shape:", self.tfidf_matrix.shape)

#         self.inverted_index = self._build_inverted_index()

#     def _retrieve_documents(self):
#         documents = []
#         with open(self.filename, 'r', encoding='latin-1') as f:
#             html_content = f.read()
#             soup = BeautifulSoup(html_content, 'html.parser')
#             book_entries = soup.find_all('body')
#             for entry in book_entries:
#                 title = entry.find('h1').get_text(strip=True) if entry.find('h1') else "N/A"
#                 price = entry.find_all('p')[0].get_text(strip=True) if entry.find_all('p') else "N/A"
#                 availability = entry.find_all('p')[1].get_text(strip=True) if len(entry.find_all('p')) > 1 else "N/A"
#                 text = f"Title: {title}\nPrice: {price}\nAvailability: {availability}"
#                 documents.append(text)
#         return documents

#     def _build_inverted_index(self):
#         inverted_index = {}
#         terms = self.vectorizer.get_feature_names_out()
#         for i, doc in enumerate(self.documents):
#             for term in terms:
#                 if term in doc:
#                     if term not in inverted_index:
#                         inverted_index[term] = []
#                     inverted_index[term].append(i)
#         return inverted_index

#     def save_index_to_pickle(self):
#         inverted_index_pickle = pickle.dumps(self.inverted_index)
#         with open('inverted_index.pkl', 'wb') as f:
#             f.write(inverted_index_pickle)
    
#     import json

#     def save_index_to_json(self, filename="index.json"):
#         index_data = {
#          "term_document_matrix_shape": list(self.tfidf_matrix.shape),
#          "inverted_index": self.inverted_index,
#          "documents": [
#                 {
#                     "id": i,
#                     "text": doc
#                 }
#                 for i, doc in enumerate(self.documents)
#         ]
#     }

#         with open(filename, "w", encoding="utf-8") as f:
#             json.dump(index_data, f, indent=4)


#     def load_index_from_pickle(self, filename):
#         with open(filename, 'rb') as f:
#             self.inverted_index = pickle.load(f)

#     def calculate_cosine_similarity(self, query):
#         query_vector = self.vectorizer.transform([query])
#         cosine_similarities = cosine_similarity(query_vector, self.tfidf_matrix)
#         scores = list(cosine_similarities[0])
#         print("Cosine similarity scores:", scores)
#         result = []
#         for i, score in enumerate(scores):
#             if score > 0 and i < len(self.documents):
#                 result.append((self.documents[i], score, self.tfidf_matrix[i]))
#         return result

# # Example usage
# #filename = "C:\\Users\\91855\\OneDrive\\Desktop\\Final_IR\\Crawler\\My_Crawler\\all_pages.html"
# filename = "../all_pages.html"

# indexer = Indexer(filename)
# indexer.save_index_to_pickle()
# indexer.save_index_to_json("index.json")

# # Later, you can load the index and perform searches
# indexer.load_index_from_pickle('inverted_index.pkl')
# query = input("Enter your query: ")
# indexer.calculate_cosine_similarity(query)


import pickle
import json
import csv
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from bs4 import BeautifulSoup

class Indexer:
    def __init__(self, filename):
        self.filename = filename
        self.documents = self._retrieve_documents()
        print(f"Retrieved {len(self.documents)} documents.")

        # TF-IDF Vectorizer
        self.vectorizer = TfidfVectorizer(stop_words='english', lowercase=True)
        self.tfidf_matrix = self.vectorizer.fit_transform(self.documents)
        print("TF-IDF matrix shape:", self.tfidf_matrix.shape)

        # Build inverted index
        self.inverted_index = self._build_inverted_index()

    def _retrieve_documents(self):
        documents = []
        with open(self.filename, 'r', encoding='latin-1') as f:
            html_content = f.read()
            soup = BeautifulSoup(html_content, 'html.parser')
            book_entries = soup.find_all('body')
            for entry in book_entries:
                title = entry.find('h1').get_text(strip=True) if entry.find('h1') else "N/A"
                paragraphs = entry.find_all('p')
                price = paragraphs[0].get_text(strip=True) if len(paragraphs) > 0 else "N/A"
                availability = paragraphs[1].get_text(strip=True) if len(paragraphs) > 1 else "N/A"
                text = f"Title: {title} | Description: {price} | Availability: {availability}"
                documents.append(text)
        return documents

    def _build_inverted_index(self):
        inverted_index = {}
        terms = self.vectorizer.get_feature_names_out()
        for i, doc in enumerate(self.documents):
            for term in terms:
                if term in doc.lower():
                    if term not in inverted_index:
                        inverted_index[term] = []
                    inverted_index[term].append(i)
        return inverted_index

    def save_index_to_pickle(self, filename="inverted_index.pkl"):
        with open(filename, 'wb') as f:
            pickle.dump(self.inverted_index, f)

    def save_index_to_json(self, filename="index.json"):
        index_data = {
            "term_document_matrix_shape": list(self.tfidf_matrix.shape),
            "inverted_index": self.inverted_index,
            "documents": [{"id": i, "text": doc} for i, doc in enumerate(self.documents)]
        }
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(index_data, f, indent=4)

    def load_index_from_pickle(self, filename):
        with open(filename, 'rb') as f:
            self.inverted_index = pickle.load(f)

    def calculate_cosine_similarity(self, query):
        query_vector = self.vectorizer.transform([query.lower().strip()])
        cosine_similarities = cosine_similarity(query_vector, self.tfidf_matrix)
        scores = list(cosine_similarities[0])
        result = []
        for i, score in enumerate(scores):
            if score > 0:
                result.append((i, score))  # store document index and score
        result = sorted(result, key=lambda x: x[1], reverse=True)
        return result

    def run_queries_from_csv(self, query_csv="queries.csv", results_csv="results.csv", top_k=5):
        with open(query_csv, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            queries = list(reader)

        with open(results_csv, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["query_id", "query_text", "document_id", "similarity_score", "rank"])

            for query in queries:
                query_id = query['query_id']
                query_text = query['query_text']
                similarities = self.calculate_cosine_similarity(query_text)
                for rank, (doc_idx, score) in enumerate(similarities[:top_k], start=1):
                    writer.writerow([query_id, query_text, doc_idx, score, rank])

        print(f"Results saved to {results_csv}")

# ------------------ Usage ------------------ #
if __name__ == "__main__":
    # Load HTML documents
    filename = "../all_pages.html"  # path to your HTML file
    indexer = Indexer(filename)

    # Save indices
    indexer.save_index_to_pickle("inverted_index.pkl")
    indexer.save_index_to_json("index.json")

    # Automatically run queries from CSV and save results
    indexer.run_queries_from_csv(query_csv="queries.csv", results_csv="results.csv", top_k=5)
