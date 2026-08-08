import { createBrowserRouter } from "react-router-dom";

// import { Login } from "./pages/Login";
// import { Register } from "./pages/Register";


import Dashboard from "./components/dashboard/Dashboard";
import Hero from "./features/Hero";

export const router = createBrowserRouter([
  {
    path: "/",
    element:<Hero/>
  },
  //https:localhost:3000
//   {
//     path: "/login",
//     element: <Login />,
//   },
//  //https:localhost:3000/login
  
]);




