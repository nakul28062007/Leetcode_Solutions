// Difficulty: Easy
// Striver: yes
package arrays;

public class LC121_BestTimeToBuyAndSellStock {
    static class Solution {
        public int maxProfit(int[] prices) {
            int buy_price = prices[0], current_profit =0, max_profit = current_profit;
            for(int i=1; i<prices.length; i++){
                if(prices[i]>buy_price){
                    current_profit = prices[i]-buy_price;
                    max_profit = Math.max(current_profit,max_profit);
                }
                else if(prices[i] < buy_price){
                    buy_price = prices[i];
                }
            }
            return max_profit;
        }

        static void main() {
            Solution obj = new Solution();
            int[] arr = {7,1,5,3,6,4};
            int ans = obj.maxProfit(arr);
            System.out.println(ans);
        }
    }

}
