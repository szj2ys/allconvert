import Header from "@/components/Header";
import Footer from "@/components/Footer";

export default function PricingPage() {
  return (
    <>
      <Header />
      <main className="flex-1 max-w-4xl mx-auto w-full px-4 py-12">
        <h1 className="text-3xl font-bold text-center mb-2">Pricing</h1>
        <p className="text-center text-gray-500 mb-10">
          Simple, transparent pricing for everyone.
        </p>

        <div className="grid md:grid-cols-2 gap-8 max-w-2xl mx-auto">
          {/* Free */}
          <div className="border border-gray-200 rounded-2xl p-8">
            <h2 className="text-xl font-bold mb-1">Free</h2>
            <p className="text-3xl font-bold mb-4">
              $0<span className="text-base font-normal text-gray-500">/month</span>
            </p>
            <ul className="space-y-3 text-sm text-gray-600 mb-8">
              <li className="flex items-center gap-2">
                <span className="text-green-500">&#10003;</span>
                100MB daily limit
              </li>
              <li className="flex items-center gap-2">
                <span className="text-green-500">&#10003;</span>
                Max 100MB per file
              </li>
              <li className="flex items-center gap-2">
                <span className="text-green-500">&#10003;</span>
                All format conversions
              </li>
              <li className="flex items-center gap-2">
                <span className="text-green-500">&#10003;</span>
                Batch conversion (up to 5)
              </li>
            </ul>
            <button className="w-full py-3 px-6 rounded-lg border border-gray-300 font-medium hover:bg-gray-50 transition-colors">
              Get Started
            </button>
          </div>

          {/* Pro */}
          <div className="border-2 border-blue-600 rounded-2xl p-8 relative">
            <span className="absolute -top-3 left-1/2 -translate-x-1/2 bg-blue-600 text-white text-xs font-bold px-3 py-1 rounded-full">
              POPULAR
            </span>
            <h2 className="text-xl font-bold mb-1">Pro</h2>
            <p className="text-3xl font-bold mb-4">
              $9.99<span className="text-base font-normal text-gray-500">/month</span>
            </p>
            <ul className="space-y-3 text-sm text-gray-600 mb-8">
              <li className="flex items-center gap-2">
                <span className="text-green-500">&#10003;</span>
                Unlimited conversions
              </li>
              <li className="flex items-center gap-2">
                <span className="text-green-500">&#10003;</span>
                Max 1GB per file
              </li>
              <li className="flex items-center gap-2">
                <span className="text-green-500">&#10003;</span>
                Priority processing
              </li>
              <li className="flex items-center gap-2">
                <span className="text-green-500">&#10003;</span>
                Batch conversion (up to 20)
              </li>
              <li className="flex items-center gap-2">
                <span className="text-green-500">&#10003;</span>
                No ads
              </li>
            </ul>
            <button className="w-full py-3 px-6 rounded-lg bg-blue-600 text-white font-medium hover:bg-blue-700 transition-colors">
              Subscribe Now
            </button>
          </div>
        </div>
      </main>
      <Footer />
    </>
  );
}
