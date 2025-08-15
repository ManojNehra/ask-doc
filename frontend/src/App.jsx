// This is the React frontend equivalent for your Streamlit-based AskDoc app.
// This assumes a FastAPI backend with endpoints: 
// - /knowledge_bases [GET, POST]
// - /knowledge_bases/:kb_name/documents [GET, POST, DELETE]
// - /ask [POST]
//
// You’ll need a backend FastAPI server to serve these endpoints.

import { useState, useEffect } from "react";
import {
  Card,
  CardContent,
  Input,
  Button,
  Textarea,
  Select,
  SelectItem,
  SelectContent, 
  Label
} from "./components/ui";

export default function AskDocApp() {
  const [kbs, setKbs] = useState([]);
  const [selectedKb, setSelectedKb] = useState("");
  const [newKb, setNewKb] = useState("");
  const [files, setFiles] = useState([]);
  const [docs, setDocs] = useState([]);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [model, setModel] = useState("ollama:phi3:mini");

  useEffect(() => {
    fetch("/api/knowledge_bases")
      .then((res) => res.json())
      .then(setKbs);
  }, []);

  useEffect(() => {
    if (selectedKb)
      fetch(`/api/knowledge_bases/${selectedKb}/documents`)
        .then((res) => res.json())
        .then(setDocs);
  }, [selectedKb]);

  const createKb = async () => {
    await fetch("/api/knowledge_bases", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: newKb }),
    });
    setNewKb("");
    const res = await fetch("/api/knowledge_bases");
    setKbs(await res.json());
  };

  const uploadFiles = async () => {
    const formData = new FormData();
    for (let file of files) formData.append("files", file);
    await fetch(`/api/knowledge_bases/${selectedKb}/documents`, {
      method: "POST",
      body: formData,
    });
    const res = await fetch(`/api/knowledge_bases/${selectedKb}/documents`);
    setDocs(await res.json());
  };

  const deleteDoc = async (doc) => {
    await fetch(`/api/knowledge_bases/${selectedKb}/documents/${doc}`, {
      method: "DELETE",
    });
    setDocs(docs.filter((d) => d !== doc));
  };

  const submitQuestion = async () => {
    const res = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, kb: selectedKb, model }),
    });
    const data = await res.json();
    setAnswer(data.answer);
    setQuestion("");
  };

  return (
    <div className="p-4 max-w-4xl mx-auto space-y-6">
      <h1 className="text-3xl font-bold">📚 AskDoc</h1>

      <Card>
        <CardContent className="space-y-4">
          <Label>Create or Select Knowledge Base</Label>
          <div className="flex gap-2">
            <Select value={selectedKb} onValueChange={setSelectedKb}>
              <SelectContent>
                <SelectItem value="">-- Select KB --</SelectItem>
                {kbs.map((kb) => (
                  <SelectItem key={kb} value={kb}>
                    {kb}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            <Input
              placeholder="New KB Name"
              value={newKb}
              onChange={(e) => setNewKb(e.target.value)}
            />
            <Button onClick={createKb}>Create</Button>
          </div>
        </CardContent>
      </Card>

      {selectedKb && (
        <Card>
          <CardContent className="space-y-4">
            <Label>Upload Documents</Label>
            <Input type="file" multiple onChange={(e) => setFiles(e.target.files)} />
            <Button onClick={uploadFiles}>Upload & Embed</Button>

            <Label>Existing Documents</Label>
            <ul className="space-y-1">
              {docs.map((doc) => (
                <li key={doc} className="flex justify-between">
                  <span>{doc}</span>
                  <Button variant="destructive" onClick={() => deleteDoc(doc)}>
                    ❌
                  </Button>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      )}

      {selectedKb && (
        <Card>
          <CardContent className="space-y-4">
            <Label>Ask a Question</Label>
            <Textarea
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Type your question here..."
            />
            <Select value={model} onValueChange={setModel}>
              <SelectContent>
                <SelectItem value="ollama:phi3:mini">ollama:phi3:mini</SelectItem>
                <SelectItem value="gemini">gemini</SelectItem>
              </SelectContent>
            </Select>
            <Button onClick={submitQuestion}>Ask</Button>

            {answer && (
              <div className="bg-green-100 p-4 rounded">
                <strong>✅ Answer:</strong>
                <p>{answer}</p>
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}
