import { Chat } from "@/components/chat";
import { Navbar } from "@/components/navbar";
import { Toaster } from "sonner";
import { cn } from "@/lib/utils";
import "./index.css";

function App() {
  return (
    <div className={cn("antialiased dark")}>
      <Toaster position="top-center" richColors />
      <Navbar />
      <Chat />
    </div>
  );
}

export default App;
