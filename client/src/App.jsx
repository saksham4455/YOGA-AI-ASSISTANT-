import React from 'react';
import ChatInterface from './components/ChatInterface';

function App() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-100 p-6">
      <div className="w-full max-w-2xl bg-white rounded-3xl shadow-2xl overflow-hidden h-[85vh] flex flex-col border border-gray-200">
        <ChatInterface />
      </div>
    </div>
  );
}

export default App;
